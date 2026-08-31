import api from "./api";

export interface LoginData {
  username: string;
  password: string;
}

export const loginUser = async (data: LoginData) => {
  const response = await api.post("/users/login", data);
  return response.data;
};