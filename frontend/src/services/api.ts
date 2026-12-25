export async function api(path: string, data?: unknown) {
  const res = await fetch(
    "/api/" + path,
    data
      ? {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-ChipForge": "local",
          },
          body: JSON.stringify(data),
        }
      : {},
  );
  const out = await res.json();
  if (res.status === 401) window.dispatchEvent(new Event("chip-expired"));
  if (!res.ok)
    throw Error(
      out.error || "Request failed. Check the design and server logs.",
    );
  return out;
}
export function download(name: string, data: any) {
  let link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob([typeof data === "string" ? data : JSON.stringify(data, null, 2)]),
  );
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
