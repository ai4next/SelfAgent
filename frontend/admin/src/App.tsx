import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { AppLayout } from "./components/AppLayout";
import { LoginPage } from "./pages/Login";
import { DashboardPage } from "./pages/Dashboard";
import { AvatarsPage } from "./pages/Avatars";
import { AvatarDetailPage } from "./pages/AvatarDetail";
import { ConversationsPage } from "./pages/Conversations";
import { SettingsPage } from "./pages/Settings";

const App: React.FC = () => (
  <Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route path="/" element={<AppLayout />}>
      <Route index element={<Navigate to="/dashboard" replace />} />
      <Route path="dashboard" element={<DashboardPage />} />
      <Route path="avatars" element={<AvatarsPage />} />
      <Route path="avatars/:id" element={<AvatarDetailPage />} />
      <Route path="conversations" element={<ConversationsPage />} />
      <Route path="settings" element={<SettingsPage />} />
    </Route>
  </Routes>
);

export default App;