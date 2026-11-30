export type CriterionStatus = "old" | "unloaded" | "loading" | "loaded";

export type Criterion = {
	id: number;
	text: string;
	status: CriterionStatus;
	last_updated: string | undefined;
	verdict: string;
	explanation: string;
};

export type PdfFile = {
	id: number;
	file: File;
};

let nextFileId = 0;

export function newCriterion(text: string, id: number, explanation: string = "...", verdict: string = "..."): Criterion {
	return {
		id,
		text,
		status: explanation == "..." ? "unloaded": "loaded",
		verdict,
		explanation,
		last_updated: explanation == "..." ? undefined: text,
	};
}

export function createPdfFile(file: File): PdfFile {
	const id = nextFileId;
	nextFileId += 1;
	return {
		id,
		file,
	};
}

export function getCriterion(
	id: number,
	criteria: Criterion[],
): Criterion | undefined {
	return criteria.find((c) => c.id === id);
}

export function isSameFile(a: File, b: File): boolean {
	return (
		a === b ||
		(a.name === b.name &&
			a.size === b.size &&
			a.lastModified === b.lastModified)
	);
}
