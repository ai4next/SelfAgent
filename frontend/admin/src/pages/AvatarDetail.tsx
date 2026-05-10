import React from "react";
import { useParams } from "react-router-dom";
import { Card, Descriptions, Tag, Statistic, Row, Col, Typography, Progress, Tabs } from "antd";
import { RobotOutlined } from "@ant-design/icons";

export const AvatarDetailPage: React.FC = () => {
  const { id } = useParams();

  return (
    <div>
      <Typography.Title level={4}>
        <RobotOutlined /> 分身详情: {id}
      </Typography.Title>

      <Row gutter={[16, 16]}>
        <Col span={16}>
          <Card title="基本信息">
            <Descriptions column={2}>
              <Descriptions.Item label="分身名称">张导的数字分身</Descriptions.Item>
              <Descriptions.Item label="状态"><Tag color="green">已激活</Tag></Descriptions.Item>
              <Descriptions.Item label="创建时间">2026-04-01</Descriptions.Item>
              <Descriptions.Item label="知识库规模">1,256 个知识块</Descriptions.Item>
              <Descriptions.Item label="风格档案" span={2}>
                <Tag>语调: 亲切</Tag>
                <Tag>句式: 口语化</Tag>
                <Tag>口头禅: 我跟你说</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="定价配置" span={2}>
                <Tag>付费问答: ¥9.90/次</Tag>
                <Tag>月度订阅: ¥49/月</Tag>
                <Tag>咨询: ¥200/次</Tag>
              </Descriptions.Item>
            </Descriptions>
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="人设一致性评分" value={88} suffix="/ 100" prefix={<Progress type="circle" percent={88} size={60} />} />
          </Card>
          <Card style={{ marginTop: 16 }}>
            <Statistic title="今日收入" value={126.50} prefix="¥" precision={2} />
            <Statistic title="本月对话" value={328} suffix="次" style={{ marginTop: 12 }} />
          </Card>
        </Col>
      </Row>

      <Card title="内容与知识库" style={{ marginTop: 16 }}>
        <Tabs items={[
          { key: "text", label: "文本素材 (12篇)", children: <div>文本内容列表...</div> },
          { key: "audio", label: "音频素材 (5个)", children: <div>音频内容列表...</div> },
          { key: "video", label: "视频素材 (3个)", children: <div>视频内容列表...</div> },
          { key: "chunks", label: "知识块 (1,256个)", children: <div>知识块列表...</div> },
        ]} />
      </Card>
    </div>
  );
};