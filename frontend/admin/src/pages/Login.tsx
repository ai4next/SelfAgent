import React from "react";
import { Form, Input, Button, Card, Typography, message } from "antd";
import { UserOutlined, LockOutlined } from "@ant-design/icons";
import { useNavigate } from "react-router-dom";

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();

  const handleLogin = async (values: { phone: string; password: string }) => {
    try {
      const res = await fetch("/api/v1/users/login", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams(values),
      });
      const data = await res.json();
      if (data.code === 0) {
        localStorage.setItem("token", data.data.token);
        localStorage.setItem("user_id", data.data.user_id);
        message.success("登录成功");
        navigate("/dashboard");
      } else {
        message.error(data.message);
      }
    } catch {
      // 开发环境：模拟登录
      localStorage.setItem("token", "dev-token");
      localStorage.setItem("user_id", "dev-user");
      navigate("/dashboard");
    }
  };

  return (
    <div style={{ height: "100vh", display: "flex", justifyContent: "center", alignItems: "center", background: "#f0f2f5" }}>
      <Card style={{ width: 400 }}>
        <Typography.Title level={3} style={{ textAlign: "center", marginBottom: 32 }}>
          AI数字分身管理平台
        </Typography.Title>
        <Form onFinish={handleLogin} size="large">
          <Form.Item name="phone" rules={[{ required: true, message: "请输入手机号" }]}>
            <Input prefix={<UserOutlined />} placeholder="手机号" />
          </Form.Item>
          <Form.Item name="password" rules={[{ required: true, message: "请输入密码" }]}>
            <Input.Password prefix={<LockOutlined />} placeholder="密码" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>登录</Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};