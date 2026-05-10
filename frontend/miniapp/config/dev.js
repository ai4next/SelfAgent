module.exports = {
  env: { NODE_ENV: '"development"' },
  defineConstants: {},
  mini: {},
  h5: {
    devServer: {
      proxy: [
        { context: ["/api"], target: "http://localhost:8000", changeOrigin: true },
      ],
    },
  },
};