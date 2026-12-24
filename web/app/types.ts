export type Credit = { artist: string; license: string; licenseUrl: string | null; source: string };
export type Breed = Credit & { name: string; slug: string; side: "left" | "center" | "right" };
export type Photo = Credit & { img: string };
/** cells: [row, column, index into photos] */
export type GridData = { breeds: Breed[]; photos: Photo[]; cells: number[][] };
