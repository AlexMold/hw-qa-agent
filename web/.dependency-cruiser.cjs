module.exports = {
  forbidden: [
    {
      name: "no-backend-import",
      severity: "error",
      comment: "web must not import backend code; only generated API types",
      from: { path: "^src" },
      to: { path: "(^|/)backend/" },
    },
    {
      name: "not-to-unresolvable",
      severity: "error",
      from: {},
      to: { couldNotResolve: true },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    tsPreCompilationDeps: true,
    tsConfig: { fileName: "tsconfig.json" },
  },
};
