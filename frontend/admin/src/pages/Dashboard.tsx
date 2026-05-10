import React from "react";
import { Row, Col, Card, Statistic, Table, Typography } from "antd";
import { RobotOutlined, MessageOutlined, DollarOutlined, UserOutlined, ArrowUpOutlined } from "@ant-design/icons";

export const DashboardPage: React.FC = () => {
  const recentConversations = [
    { key: "1", user: "用户A", avatar: "张导数字分身", content: "故宫有哪些必看景点？", time: "5分钟前", amount: "¥9.90" },
    { key: "2", user: "用户B", avatar: "李老师数字分身", content: "英语口语怎么快速提升？", time: "15分钟前", amount: "¥19.90" },
    { key: "3", user: "用户C", avatar: "王非遗数字分身", content: "剪纸艺术的历史渊源", time: "1小时前", amount: "¥4.90" },
  ];

  return (
    <div>
      <Typography.Title level={4}>数据概览</Typography.Title>
      <Row gutter={[16, 16]}>
        <Col span={6}>
          <Card><Statistic title="活跃分身" value={3} prefix={<RobotOutlined />} suffix={<span><ArrowUpOutlined /> 2</span>} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="今日对话" value={128} prefix={<MessageOutlined />} suffix={<span><ArrowUpOutlined /> 12%</span>} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="今日收入" value={386.50} prefix={<DollarOutlined />} precision={2} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="累计用户" value={156} prefix={<UserOutlined />} /></Card>
        </Col>
      </Row>

      <Typography.Title level={4} style={{ marginTop: 24 }}>最近对话</Typography.Title>
      <Table
        dataSource={recentConversations}
        columns={[
          { title: "用户", dataIndex: "user", key: "user" },
          { title: "数字分身", dataIndex: "avatar", key: "avatar" },
          { title: "对话内容", dataIndex: "content", key: "content", ellipsis: true },
          { title: "时间", dataIndex: "time", key: "time" },
          { title: "金额", dataIndex: "amount", key: "amount" },
        ]}
        pagination={false}
      />
    </div>
  );
};