
<script>
    let username = $state('');
    let password = $state('');
    let firstName = $state('');
    let lastName = $state('');
    let email = $state('');
    let emailError = $state('');
    let passwordErrors = $state([]);
    let result = $state('');

    async function login(event) {
        event.preventDefault();
        result = '';
        emailError = '';
        passwordErrors = [];

        const response = await fetch('/api/signup', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password, email })
        });

        const data = await response.json();

		console.log(data.success)

        if (response.ok && data.success) {
            window.location.href = `/`;
        } else {
            emailError = data.email_error || '';
            passwordErrors = data.password_errors || [];
            
            result = data.message || (!emailError && passwordErrors.length === 0 ? 'failed' : '');
        }
    }
</script>

<svelte:head>
    <title>AI research buddy Signup</title>
</svelte:head>

<h1 class="title">Sign Up to Create an account</h1>

<div class="center">
    <div class="move-good">
        <form onsubmit={login}>
            <input
                type="text"
                name="firstname"
                placeholder="First name"
                bind:value={firstName}
                required
            />

            <input
                type="text"
                name="lastname"
                placeholder="Last name"
                bind:value={lastName}
                required
            />
            
            <input
                type="email"
                name="email"
                placeholder="example@emailservice.com"
                bind:value={email}
                autocomplete="email"
                required
            />

            {#if emailError}
                <p class="wrong">{emailError}</p>
            {/if}
            
            <input
                type="text"
                name="username"
                placeholder="Username"
                bind:value={username}
                autocomplete="username"
                required
            />

            <input
                type="password"
                name="password"
                placeholder="Password"
                bind:value={password}
                autocomplete="current-password"
                required
            />

            {#if passwordErrors.length > 0}
                <ul class="wrong-list">
                    {#each passwordErrors as error}
                        <li>{error}</li>
                    {/each}
                </ul>
            {/if}

            <br />
            <button type="submit">CREATE ACCOUNT</button>
        </form>

        <br />

        <a href="/#/login">
            <button type="button">LOG IN</button>
        </a>

        {#if result === 'failed'}
            <h2 class="wrong">Account already exists</h2>
        {/if}
    </div>
</div>

<style>
    .title {
        text-align: center;
    }

    .center {
        display: flex;
        justify-content: center;
        align-items: center;
        border: 3px solid var(--border);
        border-radius: 3px;
        background-color: var(--bg-inner);
        color: #243119;
    }

    .wrong {
        color: var(--error);
    }

    .wrong-list {
        color: var(--error);
        text-align: left;
        margin: 10px auto;
        padding-left: 20px;
    }

    .move-good {
        text-align: center;
        padding: 2vw;
    }

    input {
        display: block;
        margin: 10px auto;
        padding: 10px;
    }

    button {
        padding: 8px 20px;
        cursor: pointer;
    }
</style>

