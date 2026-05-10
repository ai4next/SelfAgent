import { Component } from "react";
import { View, Text, Image, Navigator } from "@tarojs/components";
import "./index.scss";

interface Avatar {
  id: string;
  name: string;
  description: string;
  tag: string;
  conversationCount: number;
}

export default class Index extends Component {
  state: { avatars: Avatar[] } = {
    avatars: [
      { id: "dev-1", name: "张导 · 故宫故事", description: "10年故宫导游经验", tag: "在线", conversationCount: 856 },
      { id: "dev-2", name: "李老师 · 英语课堂", description: "20年英语教学经验", tag: "在线", conversationCount: 423 },
      { id: "dev-3", name: "王非遗 · 剪纸艺术", description: "非遗剪纸传承人", tag: "构建中", conversationCount: 0 },
    ],
  };

  render() {
    return (
      <View className="container">
        <View className="header">
          <Text className="title">AI数字分身</Text>
          <Text className="subtitle">与各行各业专家的AI分身互动交流</Text>
        </View>

        {this.state.avatars.map((a) => (
          <Navigator key={a.id} url={`/pages/chat/index?id=${a.id}`} className="card">
            <View className="card-body">
              <Text className="card-name">{a.name}</Text>
              <Text className="card-desc">{a.description}</Text>
              <View className="card-meta">
                <Text className={`tag ${a.tag === "在线" ? "online" : "building"}`}>{a.tag}</Text>
                <Text className="count">{a.conversationCount} 次对话</Text>
              </View>
            </View>
          </Navigator>
        ))}
      </View>
    );
  }
}