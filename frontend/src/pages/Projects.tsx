import { useApi } from "../hooks/useApi";
import Versions from "../components/dashboard/Versions";
export default function Projects({ open }: any) {
  const items = useApi("projects");
  return (
    <>
      <h1>Projects</h1>
      <p>Save from the workspace to keep a snapshot in the local database.</p>
      {items?.length ? (
        <Versions items={items} open={open} />
      ) : (
        <p>{items?.error || "No saved designs yet."}</p>
      )}
    </>
  );
}
