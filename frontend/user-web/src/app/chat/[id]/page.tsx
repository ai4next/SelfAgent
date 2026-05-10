"use client";
import React, { useState, useRef, useEffect } from "react";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  time: string;
  isPaid?: boolean;
}

export default function ChatPage({ params }: { params: { id: string } }) {
  const [messages, setMessages] = useState<Message[]>([
    { id: "0", role: "assistant", content: "你好呀！我是AI数字分身，有什么想聊的都可以问我。", time: new Date().toLocaleTimeString(), isPaid: false },
  ]);
  const [input, setInput] = useState("");
  const [connected, setConnected] = useState(false);
  const [quota, setQuota] = useState(3);
  const [showPay, setShowPay] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const sessionId = useRef(`session_${Date.now()}`);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    const ws = new WebSocket(
      `ws://localhost:8000/api/v1/conversations/ws/${sessionId.current}?avatar_id=${params.id}&user_id=dev-user`
    );
    ws.onopen = () => setConnected(true);
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      if (msg.type === "complete") {
        setMessages((prev) => [
          ...prev,
          {
            id: msg.payload.message_id || `msg_${Date.now()}`,
            role: "assistant",
            content: msg.payload.full_text,
            time: new Date().toLocaleTimeString(),
            isPaid: msg.payload.metadata?.is_paid,
          },
        ]);
        if (msg.payload.metadata) {
          setQuota(msg.payload.metadata.quota_remaining ?? 0);
        }
      }
    };
    ws.onclose = () => setConnected(false);
    wsRef.current = ws;
    return () => ws.close();
  }, [params.id]);

  const sendMessage = () => {
    if (!input.trim() || !wsRef.current) return;

    const messageId = `msg_${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      { id: messageId, role: "user", content: input.trim(), time: new Date().toLocaleTimeString() },
    ]);
    setInput("");

    wsRef.current.send(JSON.stringify({
      type: "message",
      payload: { text: input.trim(), message_id: messageId },
    }));
  };

  const handleBuyQuota = async () => {
    try {
      const res = await fetch("/api/v1/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: "dev-user",
          avatar_id: params.id,
          product_type: "qa",
          amount: 9.90,
          product_name: "付费问答 x 5次",
        }),
      });
      const data = await res.json();
      if (data.code === 0) {
        // 模拟支付
        await fetch(`/api/v1/orders/${data.data.order_id}/mock-callback`, { method: "POST" });
        setQuota((q) => q + 5);
        setShowPay(false);
      }
    } catch {
      setQuota((q) => q + 5);
      setShowPay(false);
    }
  };

  const styles: Record<string, React.CSSProperties> = {
    container: { maxWidth: 480, margin: "0 auto", height: "100vh", display: "flex", flexDirection: "column", background: "#f5f5f5" },
    header: { background: "#fff", padding: "12px 16px", borderBottom: "1px solid #eee", display: "flex", alignItems: "center", gap: 12, position: "sticky", top: 0, zIndex: 10 },
    backBtn: { fontSize: 20, cursor: "pointer", color: "#333", background: "none", border: "none" },
    headerTitle: { fontSize: 16, fontWeight: 600, flex: 1 },
    status: { width: 8, height: 8, borderRadius: "50%", background: connected ? "#52c41a" : "#ff4d4f" },
    messages: { flex: 1, overflow: "auto", padding: 16, display: "flex", flexDirection: "column", gap: 12 },
    userMsg: { alignSelf: "flex-end", background: "#1677ff", color: "#fff", padding: "10px 14px", borderRadius: "16px 4px 16px 16px", maxWidth: "75%", fontSize: 15, lineHeight: 1.5 },
    assistantMsg: { alignSelf: "flex-start", background: "#fff", color: "#333", padding: "10px 14px", borderRadius: "4px 16px 16px 16px", maxWidth: "75%", fontSize: 15, lineHeight: 1.5, boxShadow: "0 1px 2px rgba(0,0,0,0.04)" },
    time: { fontSize: 11, color: "#999", marginTop: 4, textAlign: "right" },
    inputBar: { background: "#fff", padding: "12px 16px", borderTop: "1px solid #eee", display: "flex", gap: 8, alignItems: "center" },
    input: { flex: 1, border: "1px solid #e8e8e8", borderRadius: 20, padding: "8px 16px", fontSize: 15, outline: "none" },
    sendBtn: { background: connected ? "#1677ff" : "#ccc", color: "#fff", border: "none", borderRadius: 20, padding: "8px 20px", fontSize: 14, fontWeight: 500, cursor: connected ? "pointer" : "not-allowed" },
    quotaBar: { background: "#fff3cd", color: "#856404", padding: "8px 16px", fontSize: 13, textAlign: "center", borderBottom: "1px solid #ffeeba" },
    payOverlay: { position: "fixed", bottom: 0, left: 0, right: 0, background: "#fff", padding: 24, borderRadius: "16px 16px 0 0", boxShadow: "0 -4px 20px rgba(0,0,0,0.15)", zIndex: 100 },
    payTitle: { fontSize: 18, fontWeight: 600, marginBottom: 16 },
    payBtn: { background: "#1677ff", color: "#fff", border: "none", borderRadius: 12, padding: "12px 24px", width: "100%", fontSize: 16, fontWeight: 500, cursor: "pointer" },
    overlay: { position: "fixed", inset: 0, background: "rgba(0,0,0,0.4)", zIndex: 99 },
  };

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <button style={styles.backBtn} onClick={() => window.location.href = "/"}>←</button>
        <div style={styles.status} />
        <span style={styles.headerTitle}>AI数字分身</span>
        <span style={{ fontSize: 12, color: "#999" }}>{quota}次剩余</span>
      </div>

      {quota <= 1 && (
        <div style={styles.quotaBar}>
          免费次数即将用完
          <span style={{ color: "#1677ff", cursor: "pointer", marginLeft: 8 }} onClick={() => setShowPay(true)}>购买更多</span>
        </div>
      )}

      <div style={styles.messages}>
        {messages.map((m) => (
          <div key={m.id} style={{ display: "flex", flexDirection: "column", alignSelf: m.role === "user" ? "flex-end" : "flex-start" }}>
            <div style={m.role === "user" ? styles.userMsg : styles.assistantMsg}>{m.content}</div>
            <div style={styles.time}>{m.time}{m.isPaid ? " · 付费" : ""}</div>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      <div style={styles.inputBar}>
        <input
          style={styles.input}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          placeholder={connected ? "输入消息..." : "连接中..."}
        />
        <button style={styles.sendBtn} onClick={sendMessage} disabled={!connected}>发送</button>
      </div>

      {showPay && <div style={styles.overlay} onClick={() => setShowPay(false)} />}
      {showPay && (
        <div style={styles.payOverlay}>
          <div style={styles.payTitle}>购买问答次数</div>
          <div style={{ marginBottom: 16, color: "#666", fontSize: 14 }}>
            付费问答 ¥9.90/5次 · 无限使用分身知识库
          </div>
          <button style={styles.payBtn} onClick={handleBuyQuota}>¥9.90 立即购买</button>
        </div>
      )}
    </div>
  );
}