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
    })

    let selectedScientificField: string = $state("")

    // field and then readable name of field
    let fields = [
        ["cs.AI", "Artificial Intelligence"],
        ["astr-ph.CO", "Cosmology and Nongalactic Astrophysics"]]
    let responses = $state(["bich"])


    let summary: {"overview": string, "paper_summaries": [{"summary": string, "title": string}]} | undefined = $state(undefined)

    type Status = 'unloaded' | 'loading' | 'loaded'; 
    let status: Status = $state("unloaded")
</script>


<h1>News</h1>

<a href="/">
    <button type="button">Main Page</button>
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
