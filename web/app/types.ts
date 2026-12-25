export type Credit = { artist: string; license: string; licenseUrl: string | null; source: string };
export type Breed = Credit & { name: string; slug: string; side: "left" | "center" | "right" };
/** also: further breeds in the mix; guess: the source wasn't sure */
export type Photo = Credit & { img: string; note?: { also: string[]; guess: boolean } };
/** cells: [row, column, index into photos] */
export type GridData = { breeds: Breed[]; photos: Photo[]; cells: number[][] };
