import axios from "axios";

const baseurl = "/api/v1"

export async function getSearchResult(query: string) {
  try {
    const url = `${baseurl}/call_external_tool`;
    const params = {
      tool_name: "web_search",
      arguments: JSON.stringify({ query }),
    };

    const resp = await axios.post(url, "", {
      params,
      // headers: { accept: "application/json" },
    });

    if (resp.status !== 200) throw new Error("request failed");
    if (!resp.data?.result) throw new Error("empty data");

    console.log(resp.data.result)

    return JSON.parse(resp.data.result).data.webPages.value;
  } catch (error: any) {
    throw `Get search result: ${error?.message || error}`;
  }
}