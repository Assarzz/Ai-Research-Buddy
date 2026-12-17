<script lang="ts">
	import { onMount } from "svelte";
	import PdfViewer from "./PdfViewer.svelte";
	import Criteria from "./Criteria.svelte";
	import { createPdfFile, isSameFile, newCriterion, type PdfFile } from "./types";


	let { user } = $props();

	let files = $state<PdfFile[]>([]);
	let activeFileId = $state<number | undefined>(undefined);

	let activeFileIndex = $derived(
		files.findIndex((f) => f.id === activeFileId),
	);
	let activeFile = $derived(
		activeFileIndex !== -1 ? files[activeFileIndex] : undefined,
	);


	let selectedPagesToExclude = $state("")
	let parsedSelectedPagesToExclude: number[] = $derived.by(() => {
		const ranges = selectedPagesToExclude.split(",");
		if (ranges.length == 0){
			return [];
		}
		let selected: Set<number> = new Set()
		
		for(const range of ranges){
			
			const boundries = range.trim().split(":");
			
			if (boundries.length != 2){
					return [];
			}
			const num1 = Number(boundries[0])
			const num2 = Number(boundries[1])
			console.log(boundries)
			console.log(num2)
			if (isNaN(num1) || isNaN(num2) || boundries[0]=="" || boundries[1] == ""){
				return [];
			}
			for (let i = num1; i<= num2; i++ ){
				selected.add(i);
			}
		}
		return [...selected];

	})

	async function handleFilePicked(file: File) {
		const existing = files.find((f) => f.file.name === file.name);
		if (existing) {
			if (!isSameFile(existing.file, file)) {
				existing.file = file;
			}
			activeFileId = existing.id;
			return;
		}

		const response = await fetch(
			`/api/get_criteria?file_name=${encodeURIComponent(file.name)}`,
		);
		if (!response.ok) {
			console.error("Failed to load file criteria:", response.status);
			return;
		}
		const data: {
			file_id: number;
			criteria: {
				criterion: string;
				id: number;
				explanation: string | null;
				verdict: string | null;
			}[];
		} = await response.json();

		const alreadyAdded = files.find((f) => f.id === data.file_id);
		if (alreadyAdded) {
			activeFileId = alreadyAdded.id;
			return;
		}

		const loadedCriteria = data.criteria.map((c) =>
			newCriterion(c.criterion, c.id, c.explanation, c.verdict),
		);
		const pdfFile = createPdfFile(file, data.file_id, loadedCriteria);
		files.push(pdfFile);
		activeFileId = pdfFile.id;
	}

	async function removeFile(id: number) {
		const idx = files.findIndex((f) => f.id === id);
		if (idx === -1) return;


		const formData = new FormData();
		formData.append("file_id", id)

		try {
			const resp = await fetch("/api/remove_file", {
				method: "POST",
				body: formData,
			});

			if (!resp.ok || !resp.body) {
				throw new Error(`Request failed with status ${resp.status}`);
			}

		} catch (err) {
			console.error("Failed to create pdf:", err);
		}

		files.splice(idx, 1);
		if (activeFileId === id) {
			const next = files[idx] ?? files[idx - 1];
			activeFileId = next?.id;
		}
	}

	onMount(async () => {
		try {
			const response = await fetch("/api/get_user");
			console.log(response);

			const data = await response.json();
			user = data.user;
			console.log(user);
			if (!user) {
				window.location.href = "/#/login";
				return;
			}


				const resp = await fetch("/api/get_all_file_ids");
				console.log(resp)
				const found_files = await resp.json();
				console.log(found_files)

				console.log(found_files.length)

				for (var i = 0; i < found_files.length; i++) {
						console.log(found_files[i])

						const criteria_resp = await fetch(
							`/api/get_criteria?file_name=${encodeURIComponent(found_files[i][1])}`,
						);
						if (!criteria_resp.ok) {
							console.error("Failed to load file criteria:", criteria_resp.status);
							return;
						}
						const data: {
							file_id: number;
							criteria: {
								criterion: string;
								id: number;
								explanation: string | null;
								verdict: string | null;
							}[];
						} = await criteria_resp.json();



						const formData = new FormData();
						formData.append("file_path", found_files[i][1])
						let pdf_file;
						try {
							const file_resp = await fetch("/api/get_file", {
								method: "POST",
								body: formData,
							});

							if (!file_resp.ok || !file_resp.body) {
								throw new Error(`Request failed with status ${resp.status}`);
							}

							console.log("got data")

							let blob = await file_resp.blob()

								console.log(blob)
								

							pdf_file = new File([await blob], found_files[i][1], {
								type: "application/pdf",
								});
						} catch (err) {
							console.error("Failed to create pdf:", err);
						}

						const loadedCriteria = data.criteria.map((c) =>
							newCriterion(c.criterion, c.id, c.explanation, c.verdict),
						);
						const pdfFile = createPdfFile(pdf_file, found_files[i][0], loadedCriteria);
						files.push(pdfFile);


				}

		} catch (err) {
			console.error(err);
		}
	});

	let mode = $state("core_eval_standard");
	
	async function logout() {
		const response = await fetch('/api/logout', {
			method: 'POST'
		});
		if (response.ok) {
            window.location.href = `/#/login`;    
			console.log("User logged out")
		}
	}

</script>

<div class="outer">
				<button class="logout_button title_button" onclick={logout}>
				<p>Log Out</p>
				<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 24 24"><title>logout</title><path fill="currentColor" d="M5 21q-.825 0-1.412-.587T3 19V5q0-.825.588-1.412T5 3h7v2H5v14h7v2zm11-4l-1.375-1.45l2.55-2.55H9v-2h8.175l-2.55-2.55L16 7l5 5z"/></svg>
			</button>

	<aside class="sidebar">
		<header class="sidebar_header">
				<div class="header_top">
						<h1 class="title">AI research buddy</h1>
			<a href="/#/news">
				<button class="title_button" type="button">
					<p>News Page</p>
					<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 24 24"><title>news</title><path fill="currentColor" d="M5 21q-.825 0-1.412-.587T3 19V5q0-.825.588-1.412T5 3h11l5 5v11q0 .825-.587 1.413T19 21zm2-4h10v-2H7zm0-4h10v-2H7zm8-4h4l-4-4zM7 9h5V7H7z"/></svg>
				</button>
				
			</a>

			</div>
			{#if user}
				<p class="subtitle">Hello: {user}</p>
			{/if}


		</header>

		<section class="files_section">
			<div class="section_header">
				<h2>Files ({files.length})</h2>
			</div>

			{#if files.length === 0}
				<p class="empty_hint">
					No PDFs opened yet. Choose a PDF file on the left to get
					started.
				</p>
			{:else}
				<ul class="file_list">
					{#each files as pdfFile (pdfFile.id)}
						{@const isActive = pdfFile.id === activeFileId}
						{@const isLoading = pdfFile.criteria.some(
							(c) => c.status === "loading",
						)}
						<li class="file_item" class:active={isActive}>
							<button
								type="button"
								class="file_select_btn"
								onclick={() => (activeFileId = pdfFile.id)}
								title={pdfFile.file.name}
							>
								<span class="file_name"
									>{pdfFile.file.name}</span
								>
								<span class="file_meta">
									{#if isLoading}
										<span class="loading_badge">...</span>
									{/if}
									{pdfFile.criteria.length}
								</span>
							</button>
							<button
								type="button"
								class="file_remove_btn"
								aria-label={`Remove ${pdfFile.file.name}`}
								title="Remove file"
								onclick={() => removeFile(pdfFile.id)}
							>
								×
							</button>
						</li>
					{/each}
				</ul>
			{/if}
		</section>

		<section class="criteria_section">
			{#if activeFileIndex !== -1}
				<Criteria bind:parsedSelectedPagesToExclude={parsedSelectedPagesToExclude} bind:pdfFile={files[activeFileIndex]}></Criteria>
			{:else}
				<p class="empty_hint">
					Select a file to view and edit its criteria.
				</p>
			{/if}
		</section>
	</aside>

	<div class="pdf_viewer">

		{#if files.length != 0}
		<div class="page_selector">

			<div >
				<h3>Excluded Pages </h3>
				<p class="empty_hint"> For example `1:4, 10:15` excludes pages 1 to 4 and 10 to 15 (inclusive).</p>
			</div>
			<div class="pages_to_exclude_input">
				<input type="text" bind:value={selectedPagesToExclude}>
				<p > Excluded pages: {parsedSelectedPagesToExclude.length} </p>
				<details>{parsedSelectedPagesToExclude}</details>
			</div>
			


		</div>
		{/if}





		<PdfViewer
			selectedPdf={activeFile?.file}
			onFilePicked={handleFilePicked}
		></PdfViewer>
	</div>
</div>

<style>
	.logout_button{
		position: fixed;
		top: 5px;
		right: 5px;
	}
	.logout_button:hover{
		color:#FF0000;
	} 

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
	
	.outer {
		display: flex;
		flex-direction: row;
		height: 100%;
		overflow: hidden;
	}

	.page_selector {
		
		flex-direction: row;
		gap: 10px;
		margin: 8px;
		
	}

	.page_selector input {
		padding: 0.35rem 0.5rem;
		margin: 0;
		background-color: var(--bg);
		color: var(--text);
		border: 1px solid var(--border);
		border-radius: 5px;
		font-size: 0.92rem;
	}

	.pages_to_exclude_input{
		display: flex;
		flex-direction: row;
		gap: 10px;
		align-items: center;
		
	}
	.pdf_viewer,
	.sidebar {
		flex: 1;
		min-width: 0;
		height: 100%;
	}

	.sidebar {
		display: flex;
		flex-direction: column;
		border-left: 3px solid var(--border);
		overflow-y: auto;
		padding: 1rem;
		box-sizing: border-box;
		gap: 1rem;
	}

	.sidebar_header {
		border-bottom: 2px solid var(--border);
		padding-bottom: 0.75rem;
	}

	.title {
		margin: 0;
		font-size: 1.5rem;
	}

	.subtitle {
		margin: 0.25rem 0 0;
		opacity: 0.8;
		font-size: 0.95rem;
	}

	.section_header {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: 0.5rem;
	}

	.section_header h2 {
		margin: 0;
		font-size: 1.05rem;
	}

	.file_list {
		list-style: none;
		margin: 0;
		padding: 0;
		display: flex;
		flex-direction: column;
		gap: 0.4rem;
		max-height: 220px;
		overflow-y: auto;
	}

	.file_item {
		display: flex;
		align-items: stretch;
		background-color: var(--bg-inner);
		border: 2px solid var(--border);
		border-radius: 8px;
		overflow: hidden;
	}

	.file_item.active {
		border-color: #3b82f6;
		background-color: #252c38;
	}

	.file_select_btn {
		flex: 1;
		min-width: 0;
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 0.5rem;
		padding: 0.55rem 0.75rem;
		background: transparent;
		border: none;
		color: var(--text);
		text-align: left;
		cursor: pointer;
		font-size: 0.92rem;
	}

	.file_select_btn:hover {
		background-color: rgba(255, 255, 255, 0.05);
	}

	.file_name {
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}

	.file_meta {
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
		flex-shrink: 0;
		font-size: 0.8rem;
		padding: 0.1rem 0.45rem;
		border-radius: 999px;
		background-color: rgba(255, 255, 255, 0.08);
	}

	.loading_badge {
		color: #60a5fa;
		font-weight: 700;
	}

	.file_remove_btn {
		background: transparent;
		border: none;
		border-left: 1px solid var(--border);
		color: var(--text);
		opacity: 0.7;
		cursor: pointer;
		padding: 0 0.65rem;
		font-size: 1.1rem;
		line-height: 1;
	}

	.file_remove_btn:hover {
		opacity: 1;
		background-color: var(--error);
	}

	.criteria_section {
		flex: 1;
		min-height: 0;
	}

	.empty_hint {
		margin: 0.25rem 0;
		opacity: 0.7;
		font-size: 0.92rem;
	}

	:global(.wrong) {
		color: var(--error);
	}

.header_top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
}

.nav_link {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;

    padding: 0.5rem 0.75rem;
    border-radius: 8px;

    color: var(--text);
    background: var(--bg);
    border: 1px solid var(--border);

    text-decoration: none;
    font-size: 0.85rem;
    white-space: nowrap;
}

.nav_link:hover {
    border-color: var(--primary);
    color: var(--primary);
}

</style>
