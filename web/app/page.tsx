import data from "@/data/grid.json";
import Grid from "./Grid";
import type { GridData } from "./types";

export default function Page() {
  return <Grid data={data as GridData} />;
}
