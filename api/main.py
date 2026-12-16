from datetime import timedelta
from flask import Flask, request, render_template_string, redirect, url_for, session, Response, jsonify, stream_with_context, send_file
from io import BytesIO
import db.verify
import db.db
import db.validate
from db.criteria import add_criterion, update_criterion, fetch_criteria, fetch_empirical_standards, get_or_create_file
from ai.pdf_evaluate import evaluate
import json
import pymupdf

app = Flask(__name__, static_folder="webpages/build/assets",
            static_url_path="/assets")
app.config.update(
    # change to .env file
    SECRET_KEY="TEMP_CHANGE_TO_REAL_SECRET_KEY___uyfdggihdisdfbsDSAFUEPFAA",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=60),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_SAMESITE="Lax",
)


# refresh session cookie on all requests
# @app.before_request
# def refresh_session():
#     session.modified = True


@app.route("/api/get_user")
def get_user():
    if (session.get("user") is None):
        return {"error": "not logged in"}, 401
    return {"user": session["user"]}


@app.route("/check_pdf_availability", methods=["GET"])
def check_pdf_availability():
    """If the server already have access to the pdf there is no need to send it over. We check the hashes"""
    hash = request.form["pdf_hash"]
    # look up hash in database if it is there return 1

    # for now just return -1
    return -1


@app.route("/api/get_session_username")
def get_session_username():
    print("api/hello")
    if (session.get("user") is None):
        print("none")
        return jsonify({"user": ""})
    print(session.get('user'))
    return jsonify({"user": session.get('user')})


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    password = data.get("password", "")

    user = None
    user_ID = None

    account = db.verify.verifyAccount(username, password)
    if account["account_validity"]:
        user = username
        user_ID = account["user_ID"]

    if user:
        session.permanent = True
        session["user_ID"] = user_ID
        session["user"] = username
        return jsonify({"success": True})

    return jsonify({"success": False}), 401

@app.route("/api/logout", methods=["POST"])
def api_logout():
    
    session["user_ID"] = None
    session["user"] = None

    return jsonify({"success": True})


@app.route("/api/signup", methods=["POST"])
def api_signup():
    data = request.get_json(silent=True) or {}

    # Account details for creating account
    username = data.get("username", "")
    first_name = data.get("first_name", "")
    last_name = data.get("last_name", "")
    password = data.get("password", "")
    email = data.get("email", "")

    password_errors = db.validate.validate_password(password)
    email_error = db.validate.validate_email(email)

    if email_error or password_errors:
        return jsonify({
            "success": False,
            "email_error": email_error,
            "password_errors": password_errors
        }), 400

    if not db.db.add_user(username, first_name, last_name, email, password):
        return jsonify({
            "success": False
        }), 409

    account = db.verify.verifyAccount(username, password)
    if account["account_validity"]:
        user_ID = account["user_ID"]
        session.permanent = True
        session['user'] = username
        session['user_ID'] = user_ID

        return jsonify({
            "success": True
        })

    return jsonify({
        "success": False
    }), 500

@app.route('/api/get_criteria')
def get_criteria():
    if session.get("user_ID") is None:
        return {"error": "not logged in"}, 401

    file_name = request.args.get("file_name")
    if not file_name:
        return {"error": "missing file_name"}, 400

    file_id = get_or_create_file(session.get("user_ID"), file_name)
    if file_id == -999:
        return {}
    criterion = fetch_criteria(session.get("user_ID"), file_id)

    return jsonify({"file_id": file_id, "criteria": criterion})


@app.route('/api/get_empirical_standards')
def get_empirical_standard():
    criterion = fetch_empirical_standards() 
    return jsonify(criterion)


@app.route('/api/update_criterion', methods=["POST"])
def update_criterion_route():
    if session.get("user") is None:
        return {"error": "not logged in"}

    data = request.get_json()
    update_criterion(data["id"],data["criterion"], data["explanation"], data["verdict"])
    return jsonify({
        "success": True
    })


@app.route('/api/add_criterion', methods=["POST"])
def add_criterion_route():
    if session.get("user") is None:
        return {"error": "not logged in"}

    data = request.get_json()
    new_id = add_criterion(session.get("user_ID"), data["file_id"], data["criterion"])
    return jsonify({
        "success": True, "id": new_id
    })


@app.route('/api/add_file', methods=["POST"])
def add_file_route():
    if (session.get("user") is None):
        return {"error": "not logged in"}, 401

    file_name = request.form.get("file_path")

    file = request.files.get("pdfFile")
    if file is None:
        return {"error": "no pdf uploaded"}

    pdf_bytes = file.read()
    
    db.db.create_file(session.get("user_ID"), file_name, pdf_bytes)
    return jsonify({
        "success": True,
    })


@app.route('/api/get_file', methods=["POST"])
def get_file_route():
    if (session.get("user") is None):
        return {"error": "not logged in"}, 401

    print("Cookies:", request.cookies)
    print("Session:", dict(session))
    print("User:", session.get("user"))
    

    file_name = request.form.get("file_path")
    
    return send_file(
            BytesIO(db.db.get_file(session.get("user_ID"), file_name)), 
            mimetype="application/pdf",
            download_name=file_name)


@app.route('/api/remove_file', methods=["POST"])
def remove_file_route():
    if (session.get("user") is None):
        return {"error": "not logged in"}, 401
    file_id = request.form.get("file_id")
    db.db.remove_file(session["user_ID"], file_id)

    return jsonify({
        "success": True,
    })




@app.route('/api/get_all_file_ids', methods=["GET"])
def get_all_file_ids():
    if (session.get("user") is None):
        return {"error": "not logged in"}, 401

    return jsonify( db.db.get_all_files(session['user_ID']) )


@app.route("/api/grade_paper", methods=["POST"])
def api_grade_paper():
    if (session.get("user") is None):
        return "Not logged in", 403
    if session.get("user") is None:
        return {"error": "not logged in"}

    file = request.files.get("pdfFile")
    if file is None:
        return {"error": "no pdf uploaded"}

    pdf_bytes = file.read()
    criteria = request.form.getlist("criteria")
    pages_to_exclude = request.form.getlist("pages")
    pages_to_exclude = sorted(list(map(int, pages_to_exclude)))
    @stream_with_context
    def generate():
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
            for result in evaluate(doc, criteria, pages_to_exclude):
                yield json.dumps(result) + "\n"
    return Response(generate(), mimetype="application/x-ndjson")



from ai.pdf_summarize import summarize
from api.arxiv import get_valid_fields


@app.route("/api/arxiv_fields")
def api_arxiv_fields():
    return jsonify(get_valid_fields())


@app.route("/api/get_summary", methods=["POST"])
def api_get_summary():
    if (session.get("user") is None):
        return "Not logged in", 403
    if session.get("user") is None:
        return {"error": "not logged in"}

    scientific_field = request.form.get("scientific_field")
    print("here")
    return jsonify(summarize(scientific_field, 5))
