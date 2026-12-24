export type Credit = { artist: string; license: string; licenseUrl: string | null; source: string };
export type Breed = Credit & { name: string; slug: string; group: string; side: "left" | "center" | "right" };
export type Mix = Credit & { a: number; b: number; img: string };
export type GridData = { start: { row: number; col: number }; breeds: Breed[]; mixes: Mix[] };
