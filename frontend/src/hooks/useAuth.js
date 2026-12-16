import { useContext } from "react";
import { AuthContext } from "../context/authContexto";

export default function useAuth() {
  return useContext(AuthContext);
}
