import React from "react";
import { Card, Form, InputNumber, Switch, Button, Typography, Divider, Select, message } from "antd";

export const SettingsPage: React.FC = () => {
  const [form] = Form.useForm();

  const handleSave = () => {
    message.success("保存成功");
  };

  return (
    <div style={{ maxWidth: 600 }}>
      <Typography.Title level={4}>系统设置</Typography.Title>

      <Card title="分身默认配置" style={{ marginBottom: 16 }}>
        <Form form={form} layout="vertical" initialValues={{ free_quota: 3, qa_price: 9.9, monthly_price: 49, consultation_price: 200 }}>
          <Form.Item name="free_quota" label="每日免费问答次数">
            <InputNumber min={0} max={20} />
          </Form.Item>
          <Form.Item name="qa_price" label="默认付费问答价格 (元)">
            <InputNumber min={0} precision={2} prefix="¥" />
          </Form.Item>
          <Form.Item name="monthly_price" label="默认月度订阅价格 (元)">
            <InputNumber min={0} precision={2} prefix="¥" />
          </Form.Item>
          <Form.Item name="consultation_price" label="默认咨询价格 (元)">
            <InputNumber min={0} precision={2} prefix="¥" />
          </Form.Item>
        </Form>
      </Card>

      <Card title="人设一致性" style={{ marginBottom: 16 }}>
        <Form layout="vertical" initialValues={{ threshold_normal: 0.8, threshold_warning: 0.6, auto_review: true }}>
          <Form.Item label="正常输出阈值">
            <InputNumber min={0} max={1} step={0.05} />
          </Form.Item>
          <Form.Item label="触发重写阈值">
            <InputNumber min={0} max={1} step={0.05} />
          </Form.Item>
          <Form.Item label="自动审核高风险对话" valuePropName="checked">
            <Switch />
          </Form.Item>
        </Form>
      </Card>

      <Card title="分账设置" style={{ marginBottom: 16 }}>
        <Form layout="vertical" initialValues={{ platform_ratio: 30, ip_ratio: 70 }}>
          <Form.Item label="平台分成比例 (%)">
            <InputNumber min={0} max={100} formatter={(v) => `${v}%`} />
          </Form.Item>
          <Form.Item label="IP主分成比例 (%)">
            <InputNumber min={0} max={100} formatter={(v) => `${v}%`} />
          </Form.Item>
        </Form>
      </Card>

      <Button type="primary" onClick={handleSave}>保存设置</Button>
    </div>
  );
};