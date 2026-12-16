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


    let summary: {"overview": string, "paper_summaries": [{"summary": string, "title": string}]} | undefined = $state(undefined)

    type Status = 'unloaded' | 'loading' | 'loaded'; 
    let status: Status = $state("unloaded")
</script>


<h1>News</h1>

<a href="/">
    <button class="title_button" type="button">
        <p>Main Page</p>
        <svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 24 24"><title>news</title><path fill="currentColor" d="M5 21q-.825 0-1.412-.587T3 19V5q0-.825.588-1.412T5 3h11l5 5v11q0 .825-.587 1.413T19 21zm2-4h10v-2H7zm0-4h10v-2H7zm8-4h4l-4-4zM7 9h5V7H7z"/></svg>
    </button>
    
</a>


<h3>Which field to get summary on</h3>
<select name="scientific field" id="" bind:value={selectedScientificField}>
    {#each fields as field}
        <option value={field[0]}> {field[1]}</option>
    {/each}
</select>


<input type="button" value="Get Summary" disabled={status === "loading"} onclick={async ()=>{
		status = "loading"
        const formData = new FormData();
		formData.append("scientific_field", selectedScientificField);

        const resp = await fetch("/api/get_summary", {
            method: "POST",
            body: formData,
        });

        if (!resp.ok || !resp.body) {
            status = "unloaded"
            throw new Error(`Request failed with status ${resp.status}`);
            
        }

        const data = await resp.json()
        summary = data
        status = "loaded"


}}>


    <div>
        <Status status={status}></Status>
    </div>
{#if summary}

    
    <section>{summary["overview"]}</section>    
    {#each summary["paper_summaries"] as paper_summary}
        <h3>{paper_summary["title"]}</h3>
        <section>{paper_summary["summary"]}</section>
    {/each}
{/if}



<style>

    .title_button{
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
		border-radius: 6px;
		border: 2px solid var(--border);
		background-color: var(--bg-inner);
		color: var(--text);
		cursor: pointer;
		font-size: 0.9rem;
	}
</style>