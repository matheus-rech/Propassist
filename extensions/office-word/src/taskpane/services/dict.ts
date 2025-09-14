import axios from "axios";

const baseurl = "/api/v1"

export async function getDictResult(query: string) {
  try {
    const url = `${baseurl}/call_external_tool`;
    const params = {
      tool_name: "lookup_dictionary",
      arguments: JSON.stringify({ query }),
    };

    const resp = await axios.post(url, "", {
      params,
    });

    console.log(resp)

    if (resp.status !== 200) throw new Error("request failed");
    if (!resp.data?.result) throw new Error("empty data");

    return JSON.parse(resp.data.result);
  } catch (error: any) {
    throw `Get dict result: ${error?.message || error}`;
  }
}