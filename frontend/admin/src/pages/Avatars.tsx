import React, { useState } from "react";
import { Card, Table, Button, Modal, Form, Input, Tag, Space, Typography, message, Select } from "antd";
import { PlusOutlined, EyeOutlined, PauseCircleOutlined, PlayCircleOutlined } from "@ant-design/icons";
import { useNavigate } from "react-router-dom";

export const AvatarsPage: React.FC = () => {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [form] = Form.useForm();

  const avatars = [
    { key: "1", id: "dev-1", name: "张导的数字分身", description: "10年故宫导游经验", status: "active", conversations: 856, income: 4560.00, created: "2026-04-01" },
    { key: "2", id: "dev-2", name: "李老师的英语课堂", description: "20年英语教学经验", status: "active", conversations: 423, income: 2380.00, created: "2026-04-10" },
    { key: "3", id: "dev-3", name: "王非遗剪纸传承", description: "剪纸非遗传承人", status: "building", conversations: 0, income: 0, created: "2026-05-01" },
  ];

  const handleCreate = async (values: any) => {
    try {
      const res = await fetch("/api/v1/avatars", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ owner_id: localStorage.getItem("user_id"), ...values }),
      });
      const data = await res.json();
      if (data.code === 0) {
        message.success("创建成功");
        setOpen(false);
        form.resetFields();
      } else {
        message.error(data.message);
      }
    } catch {
      message.success("创建成功（开发模式）");
      setOpen(false);
    }
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 16 }}>
        <Typography.Title level={4}>数字分身管理</Typography.Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setOpen(true)}>创建分身</Button>
      </div>

      <Table
        dataSource={avatars}
        columns={[
          { title: "名称", dataIndex: "name", key: "name" },
          { title: "描述", dataIndex: "description", key: "description" },
          {
            title: "状态", dataIndex: "status", key: "status",
            render: (s: string) => <Tag color={s === "active" ? "green" : "orange"}>{s === "active" ? "已激活" : "构建中"}</Tag>,
          },
          { title: "对话数", dataIndex: "conversations", key: "conversations" },
          { title: "累计收入", dataIndex: "income", key: "income", render: (v: number) => `¥${v.toFixed(2)}` },
          { title: "创建时间", dataIndex: "created", key: "created" },
          {
            title: "操作", key: "action",
            render: (_: any, record: any) => (
              <Space>
                <Button type="link" icon={<EyeOutlined />} onClick={() => navigate(`/avatars/${record.id}`)}>查看</Button>
                <Button type="link" icon={record.status === "active" ? <PauseCircleOutlined /> : <PlayCircleOutlined />}>
                  {record.status === "active" ? "暂停" : "激活"}
                </Button>
              </Space>
            ),
          },
        ]}
      />

      <Modal title="创建数字分身" open={open} onOk={() => form.submit()} onCancel={() => setOpen(false)}>
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="name" label="分身名称" rules={[{ required: true }]}>
            <Input placeholder="例如：张导的数字分身" />
          </Form.Item>
          <Form.Item name="description" label="分身描述">
            <Input.TextArea rows={3} placeholder="介绍这个分身的知识领域和风格特点" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};