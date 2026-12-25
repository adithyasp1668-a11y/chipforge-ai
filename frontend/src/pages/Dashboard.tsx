import { history } from "../store/history";
import Versions from "../components/dashboard/Versions";
export default function Dashboard({ open }: any) {
  const h = history();
  return (
    <>
      <h1>Run history</h1>
      <p>Latest 40 runs and review decisions in this browser tab for the current account.</p>
      <Versions items={h} open={open} />
    </>
  );
}
