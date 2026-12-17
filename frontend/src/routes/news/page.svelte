<script lang="ts">
    import { onMount } from "svelte";
    import Status from "./Status.svelte";


	let { user } = $props();

    onMount(async ()=>{
        const response = await fetch("/api/get_user");
        console.log(response);

        const data = await response.json();
        user = data.user;
        console.log(user);
        if (!user) {
            window.location.href = "/#/login";
            return;
        }

        const fieldsResp = await fetch("/api/arxiv_fields");
        if (fieldsResp.ok) {
            fields = await fieldsResp.json();
            if (fields.length > 0) {
                selectedScientificField = fields[0][0];
            }
        }
    })

    let selectedScientificField: string = $state("")

    // field and then readable name of field
    let fields: [string, string][] = $state([])
    let responses = $state(["bich"])


		type Paper = {
			pdf_url: string;
			title: string;
		};

		type PaperSummary = {
			summary: string;
			title: string;
		};

		type Summary = {
			overview: string;
			papers: Paper[];
			paper_summaries: PaperSummary[];
		};

		let summary: Summary | undefined = $state(undefined);

    type Status = 'unloaded' | 'loading' | 'loaded'; 
    let status: Status = $state("unloaded")
</script>


<div class="page">
    <header class="header">
        <div>
            <h1>News & Research</h1>
            <p class="subtitle">Explore the latest research in your scientific field.</p>
        </div>

        <a href="/" class="title_button">
            <svg xmlns="http://www.w3.org/2000/svg"
                width="1.2em" height="1.2em"
                viewBox="0 0 24 24">
                <path fill="currentColor"
                    d="M5 21q-.825 0-1.412-.587T3 19V5q0-.825.588-1.412T5 3h11l5 5v11q0 .825-.587 1.413T19 21zm2-4h10v-2H7zm0-4h10v-2H7zm8-4h4l-4-4zM7 9h5V7H7z"/>
            </svg>
            Main Page
        </a>
    </header>

    <main>
        <div class="controls">
            <h2>Research preferences</h2>
            <p>Select a scientific field to generate a research overview.</p>

            <label for="scientific-field">Scientific field</label>

            <select
                id="scientific-field"
                name="scientific-field"
                bind:value={selectedScientificField}
            >
                {#each fields as field}
                    <option value={field[0]}>{field[1]}</option>
                {/each}
            </select>

				<div class="padding_cls">
            <input
                class="title_button"
                type="button"
                value={status === "loading" ? "Generating..." : "Get Summary"}
                disabled={status === "loading" || !selectedScientificField}
                onclick={async () => {
                    status = "loading";

                    try {
                        const formData = new FormData();
                        formData.append("scientific_field", selectedScientificField);

                        const resp = await fetch("/api/get_summary", {
                            method: "POST",
                            body: formData,
                        });

                        if (!resp.ok) {
                            throw new Error(`Request failed: ${resp.status}`);
                        }

                        summary = await resp.json();


						console.log("Summary:", summary);
						console.log("First paper URL:", summary.papers[0]?.pdf_url);

                        status = "loaded";
                    } catch (error) {
                        status = "unloaded";
                        console.error(error);
                    }
                }}
            />
            <Status status={status}></Status>
				</div>
        </div>

        {#if summary}
            <div class="results">
                <h2>Research overview</h2>

                <section class="overview">
                    {summary.overview}
                </section>

                <h2 class="papers-heading">Latest papers</h2>

				<div class="papers">
					{#each summary.paper_summaries as paper_summary, i}
						<a
							href={summary.papers[i]?.pdf_url}
							target="_blank"
							rel="noopener noreferrer"
							class="paper-card"
						>
							<h3>{paper_summary.title}</h3>
							<p>{paper_summary.summary}</p>
							<span class="paper-link">Read paper →</span>
						</a>
					{/each}
				</div>
            </div>
        {/if}
    </main>
</div>



<style>

:global(body) {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, sans-serif;
}

.page {
    max-width: 1000px;
    margin: 0 auto;
    padding: 3rem 2rem;
}

.header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
    margin-bottom: 3rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid var(--border);
}

h1 {
    font-size: 2.2rem;
    margin: 0;
    font-weight: 700;
}

.subtitle {
    color: var(--text-muted);
    margin-top: 0.5rem;
}

.title_button {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.65rem 1rem;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--bg-inner);
    color: var(--text);
    text-decoration: none;
    font-size: 0.9rem;
    transition: background 0.2s, transform 0.2s;
}

.title_button:hover {
    background: var(--border);
    transform: translateY(-2px);
}

.controls {
    background: var(--bg-inner);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 2rem;
    margin-bottom: 2.5rem;
}

.controls h2 {
    margin-top: 0;
    font-size: 1.4rem;
}

.controls p {
    color: var(--text-muted);
    margin-bottom: 1.5rem;
}

label {
    display: block;
    font-weight: 600;
    margin-bottom: 0.5rem;
}

select {
    display: block;
    width: 100%;
    padding: 0.85rem 1rem;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--text);
    font-size: 1rem;
    margin-bottom: 1rem;
    cursor: pointer;
}

.generate-button {
    padding: 0.85rem 1.5rem;
    border: none;
    border-radius: 8px;
    background: var(--accent);
    color: white;
    font-size: 1rem;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.2s, transform 0.2s;
}

.generate-button:hover:not(:disabled) {
    opacity: 0.85;
    transform: translateY(-2px);
}

.generate-button:disabled {
    opacity: 0.5;
    cursor: not-allowed;
}

.results {
    margin-top: 3rem;
}

.results > h2 {
    font-size: 1.6rem;
    margin-bottom: 1rem;
}

.overview {
    padding: 1.5rem;
    background: var(--bg-inner);
    border: 1px solid var(--border);
    border-radius: 12px;
    line-height: 1.8;
    white-space: pre-wrap;
}

.papers-heading {
    margin-top: 3rem;
}

.papers {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 1.25rem;
}

.paper-card {
    padding: 1.5rem;
    background: var(--bg-inner);
    border: 1px solid var(--border);
    border-radius: 12px;
    transition: transform 0.2s, border-color 0.2s;
}

.paper-card:hover {
    transform: translateY(-3px);
    border-color: var(--accent);
}

.paper-card h3 {
    margin-top: 0;
    font-size: 1.15rem;
    line-height: 1.5;
}

.paper-card p {
    line-height: 1.75;
    color: var(--text-muted);
    white-space: pre-wrap;
}
.padding_cls {
		margin: 5px;
}

.paper-card {
    display: block;
    padding: 1.5rem;
    background: var(--bg-inner);
    border: 1px solid var(--border);
    border-radius: 12px;
    transition: transform 0.2s, border-color 0.2s;

    text-decoration: none;
    color: var(--text);
    cursor: pointer;
}

.paper-card:hover {
    transform: translateY(-3px);
    border-color: var(--accent);
}

.paper-link {
    display: inline-block;
    margin-top: 1rem;
    color: var(--accent);
    font-weight: 600;
    font-size: 0.9rem;
}

</style>
