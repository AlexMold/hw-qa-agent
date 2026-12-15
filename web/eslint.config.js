import eslint from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "node_modules", "src/api/generated", ".dependency-cruiser.cjs"] },
  eslint.configs.recommended,
  ...tseslint.configs.recommended,
);
