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
	criteria: Criterion[];
};

export function newCriterion(
	text: string,
	id: number,
	explanation?: string | null,
	verdict?: string | null,
): Criterion {
	const hasFeedback = explanation != null && explanation !== "...";
	return {
		id,
		text,
		status: hasFeedback ? "loaded" : "unloaded",
		verdict: verdict ?? "...",
		explanation: explanation ?? "...",
		last_updated: hasFeedback ? text : undefined,
	};
}

export function createPdfFile(
	file: File,
	id: number,
	criteria: Criterion[] = [],
): PdfFile {
	return {
		id,
		file,
		criteria,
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
