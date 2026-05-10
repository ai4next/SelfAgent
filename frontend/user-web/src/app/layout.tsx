import React from "react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "AI数字分身 - 与有趣灵魂对话",
  description: "与各行各业专家的AI数字分身互动交流",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no" />
        <link rel="icon" href="/favicon.ico" />
      </head>
      <body style={{ margin: 0, fontFamily: "-apple-system, BlinkMacSystemFont, sans-serif", background: "#f5f5f5" }}>
        {children}
      </body>
    </html>
  );
}