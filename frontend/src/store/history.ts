let owner = "";
export function setOwner(id: string) {
  owner = id || "";
}
export const history = () =>
  JSON.parse(sessionStorage.getItem("cf8:" + owner) || "[]");
export function record(data: any) {
  if (owner)
    sessionStorage.setItem(
      "cf8:" + owner,
      JSON.stringify(
        [{ ...data, date: new Date().toLocaleString() }, ...history()].slice(
          0,
          40,
        ),
      ),
    );
}
