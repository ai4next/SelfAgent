import { Component } from "react";
import { View, Text, Input, ScrollView } from "@tarojs/components";
import Taro from "@tarojs/taro";
import "./index.scss";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
}

export default class Chat extends Component {
  state: { messages: Message[]; inputText: string; connected: boolean } = {
    messages: [{ id: "0", role: "assistant", content: "你好呀！我是AI数字分身，有什么想聊的都可以问我。" }],
    inputText: "",
    connected: false,
  };

  ws: WebSocket | null = null;
  sessionId = `session_${Date.now()}`;

  componentDidMount() {
    const { id } = Taro.getCurrentInstance().router?.params || {};
    if (!id) return;

    const wsUrl = `ws://localhost:8000/api/v1/conversations/ws/${this.sessionId}?avatar_id=${id}&user_id=dev-user`;
    this.ws = new WebSocket(wsUrl);
    this.ws.onopen = () => this.setState({ connected: true });
    this.ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "complete") {
        this.setState((prev: { messages: Message[] }) => ({
          messages: [
            ...prev.messages,
            { id: `msg_${Date.now()}`, role: "assistant", content: msg.payload.full_text },
          ],
        }));
      }
    };
  }

  componentWillUnmount() {
    this.ws?.close();
  }

  sendMessage = () => {
    const text = this.state.inputText.trim();
    if (!text || !this.ws) return;

    this.setState((prev: { messages: Message[]; inputText: string }) => ({
      messages: [...prev.messages, { id: `msg_${Date.now()}`, role: "user", content: text }],
      inputText: "",
    }));

    this.ws.send(JSON.stringify({ type: "message", payload: { text, message_id: `msg_${Date.now()}` } }));
  };

  render() {
    return (
      <View className="chat-container">
        <View className="header">
          <Text className="back-btn" onClick={() => Taro.navigateBack()}>←</Text>
          <Text className="title">AI数字分身</Text>
          <Text className={`status ${this.state.connected ? "online" : "offline"}`}>
            {this.state.connected ? "在线" : "连接中"}
          </Text>
        </View>

        <ScrollView className="messages" scrollY scrollIntoView="bottom">
          {this.state.messages.map((m) => (
            <View key={m.id} className={`msg ${m.role === "user" ? "user" : "assistant"}`}>
              <Text>{m.content}</Text>
            </View>
          ))}
          <View id="bottom" />
        </ScrollView>

        <View className="input-bar">
          <Input
            className="input"
            value={this.state.inputText}
            onInput={(e) => this.setState({ inputText: e.detail.value })}
            placeholder="输入消息..."
            confirmType="send"
            onConfirm={this.sendMessage}
          />
          <Text className="send-btn" onClick={this.sendMessage}>发送</Text>
        </View>
      </View>
    );
  }
}