export default defineAppConfig({
  pages: ["pages/index/index", "pages/chat/index"],
  window: {
    backgroundTextStyle: "light",
    navigationBarBackgroundColor: "#fff",
    navigationBarTitleText: "AI数字分身",
    navigationBarTextStyle: "black",
  },
  requiredBackgroundModes: ["audio"],  // 语音输入
});