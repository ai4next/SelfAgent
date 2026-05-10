"use client";
import React, { useState, useEffect } from "react";

interface Avatar {
  id: string;
  name: string;
  description: string;
  greeting: string;
  status: string;
  stats: { total_conversations: number };
}

export default function HomePage() {
  const [avatars, setAvatars] = useState<Avatar[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // 开发环境：模拟数据
    setTimeout(() => {
      setAvatars([
        {
          id: "dev-1",
          name: "张导 · 故宫故事",
          description: "10年故宫导游经验，带你发现故宫的每一个角落",
          greeting: "你好呀！我在故宫做了十年导游，想知道什么尽管问！",
          status: "active",
          stats: { total_conversations: 856 },
        },
        {
          id: "dev-2",
          name: "李老师 · 英语课堂",
          description: "20年一线英语教学，帮你轻松掌握英语",
          greeting: "Hi! 我是李老师，学英语最重要的就是开口说！",
          status: "active",
          stats: { total_conversations: 423 },
        },
        {
          id: "dev-3",
          name: "王非遗 · 剪纸艺术",
          description: "非遗剪纸传承人，让传统艺术走进生活",
          greeting: "欢迎来到剪纸的世界！",
          status: "building",
          stats: { total_conversations: 0 },
        },
      ]);
      setLoading(false);
    }, 300);
  }, []);

  const styles: Record<string, React.CSSProperties> = {
    container: { maxWidth: 480, margin: "0 auto", padding: 16 },
    header: { textAlign: "center", padding: "32px 0 24px" },
    title: { fontSize: 24, fontWeight: 700, margin: 0, color: "#1a1a1a" },
    subtitle: { fontSize: 14, color: "#666", marginTop: 8 },
    card: {
      background: "#fff",
      borderRadius: 16,
      padding: 20,
      marginBottom: 16,
      boxShadow: "0 2px 8px rgba(0,0,0,0.06)",
      cursor: "pointer",
      transition: "transform 0.2s",
      opacity: 1,
    },
    cardDisabled: { opacity: 0.6, cursor: "default" },
    cardTitle: { fontSize: 18, fontWeight: 600, color: "#1a1a1a", marginBottom: 4 },
    cardDesc: { fontSize: 14, color: "#666", marginBottom: 12, lineHeight: 1.5 },
    meta: { display: "flex", gap: 12, fontSize: 12, color: "#999" },
    tag: { background: "#e8f4fd", color: "#1677ff", padding: "2px 8px", borderRadius: 4, fontSize: 12 },
    loadingContainer: { textAlign: "center", padding: 60, color: "#999" },
  };

  if (loading) {
    return <div style={styles.loadingContainer}>加载中...</div>;
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1 style={styles.title}>AI数字分身</h1>
        <p style={styles.subtitle}>与各行各业专家的AI分身互动交流</p>
      </div>

      {avatars.map((a) => (
        <div
          key={a.id}
          style={{ ...styles.card, ...(a.status === "building" ? styles.cardDisabled : {}) }}
          onClick={() => {
            if (a.status === "active") {
              window.location.href = `/chat/${a.id}`;
            }
          }}
        >
          <div style={styles.cardTitle}>{a.name}</div>
          <div style={styles.cardDesc}>{a.description}</div>
          <div style={styles.meta}>
            <span style={styles.tag}>{a.status === "active" ? "在线" : "构建中"}</span>
            <span>{a.stats.total_conversations} 次对话</span>
          </div>
        </div>
      ))}
    </div>
  );
}