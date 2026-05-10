import React, { useState } from "react";
import { Card, Table, Tag, Select, Space, Typography, Input, Button } from "antd";
import { SearchOutlined, FilterOutlined } from "@ant-design/icons";

export const ConversationsPage: React.FC = () => {
  const conversations = [
    { key: "1", user: "用户A", avatar: "张导数字分身", content: "故宫有哪些必看景点？", intent: "paid_qa", consistency: 0.92, amount: "¥9.90", status: "completed", time: "2026-05-10 14:30" },
    { key: "2", user: "用户B", avatar: "李老师英语课堂", content: "怎么背单词更有效？", intent: "paid_qa", consistency: 0.88, amount: "¥19.90", status: "completed", time: "2026-05-10 14:15" },
    { key: "3", user: "用户C", avatar: "张导数字分身", content: "你好！", intent: "free_chat", consistency: 0.95, amount: "免费", status: "completed", time: "2026-05-10 13:50" },
    { key: "4", user: "用户D", avatar: "王非遗剪纸传承", content: "剪纸需要哪些工具？", intent: "paid_qa", consistency: 0.65, amount: "¥4.90", status: "review", time: "2026-05-10 13:20" },
  ];

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 16 }}>
        <Typography.Title level={4}>对话记录</Typography.Title>
        <Space>
          <Input prefix={<SearchOutlined />} placeholder="搜索对话内容" style={{ width: 200 }} />
          <Select defaultValue="" style={{ width: 120 }} options={[{ value: "", label: "全部意图" }, { value: "paid_qa", label: "付费问答" }, { value: "free_chat", label: "免费聊天" }]} />
          <Select defaultValue="" style={{ width: 120 }} options={[{ value: "", label: "全部状态" }, { value: "review", label: "待审核" }, { value: "completed", label: "已完成" }]} />
        </Space>
      </div>

      <Table
        dataSource={conversations}
        columns={[
          { title: "用户", dataIndex: "user", key: "user" },
          { title: "数字分身", dataIndex: "avatar", key: "avatar" },
          { title: "对话内容", dataIndex: "content", key: "content", ellipsis: true },
          {
            title: "意图", dataIndex: "intent", key: "intent",
            render: (i: string) => <Tag color={i === "paid_qa" ? "blue" : "green"}>{i === "paid_qa" ? "付费问答" : "免费聊天"}</Tag>,
          },
          {
            title: "一致性", dataIndex: "consistency", key: "consistency",
            render: (s: number) => {
              const color = s >= 0.8 ? "green" : s >= 0.6 ? "orange" : "red";
              return <Tag color={color}>{(s * 100).toFixed(0)}%</Tag>;
            },
          },
          { title: "金额", dataIndex: "amount", key: "amount" },
          {
            title: "状态", dataIndex: "status", key: "status",
            render: (s: string) => <Tag color={s === "completed" ? "green" : "orange"}>{s === "completed" ? "已完成" : "待审核"}</Tag>,
          },
          { title: "时间", dataIndex: "time", key: "time" },
        ]}
      />
    </div>
  );
};