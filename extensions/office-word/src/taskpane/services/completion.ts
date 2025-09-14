import axios from "axios";
import { ApiResponse } from "../models/base";
import { CompletionRequestData, CompletionResponseData } from "../models/completion";

const baseurl = "/api/v1"

export async function getCompletion(data: CompletionRequestData) {
  try {
    const resp = await axios.post<ApiResponse<CompletionResponseData>>(
      baseurl + '/completion',
      data
    )
    
    if (resp.status != 200) throw `request failed`;
    if (resp.data.isError) throw `${resp.data.message}`;
    if (!resp.data.data) throw `empty data`;

    return resp.data;
  } catch (error) {
    var errmessage = `Get completion: ${error}`
    throw errmessage;
  }
};