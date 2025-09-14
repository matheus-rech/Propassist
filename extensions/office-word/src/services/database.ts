import axios from "axios";
import { ApiResponse } from "../models/base";
import { DatasetDto } from "../models/database";

const baseurl = "/api/v1"

export async function listKnowledgeDatasets() {
  try {
    const resp = await axios.get<ApiResponse<DatasetDto[]>>(
      baseurl + '/list_knowledge_datasets',
    )
    
    if (resp.status != 200) throw `request failed`;
    if (resp.data.isError) throw `${resp.data.message}`;
    if (!resp.data.data) throw `empty data`;

    return resp.data;
  } catch (error) {
    var errmessage = `list knowledge datasets: ${error}`
    throw errmessage;
  }
};