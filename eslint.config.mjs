import nextPlugin from "@next/eslint-plugin-next";
import jsxA11y from "eslint-plugin-jsx-a11y";
import tseslint from "typescript-eslint";

export default tseslint.config(
  {
    ignores: ["**/node_modules/**", "**/.next/**", "**/dist/**", "**/next-env.d.ts", "apps/api/**"],
  },
  ...tseslint.configs.strictTypeChecked,
  {
    languageOptions: {
      parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname },
    },
  },
  {
    files: ["apps/web/**/*.{ts,tsx}"],
    plugins: { "@next/next": nextPlugin },
    settings: { next: { rootDir: "apps/web" } },
    rules: { ...nextPlugin.configs["core-web-vitals"].rules },
  },
  { files: ["apps/web/**/*.tsx"], ...jsxA11y.flatConfigs.recommended },
  { files: ["**/*.mjs", "apps/web/next.config.ts"], ...tseslint.configs.disableTypeChecked },
);
