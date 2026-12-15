import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import {
  isLlmConfiguredLocally,
  isServerLlmConfigured,
  loadLlmSettings,
  type LlmSettingsMeta,
} from "../llmSettings";

export interface LlmInitState {
  llmConfigured: boolean;
  llmCheckDone: boolean;
  /** 当前 AI 输出是否来自 Mock（演示）模型——界面必须标注，不能当成真实分析。 */
  llmMock: boolean;
  setupOpen: boolean;
  setSetupOpen: (open: boolean) => void;
  handleConfigured: () => void;
}

export function useLlmInit(): LlmInitState {
  const [llmConfigured, setLlmConfigured] = useState(false);
  const [llmCheckDone, setLlmCheckDone] = useState(false);
  const [llmMock, setLlmMock] = useState(() => loadLlmSettings().useMock);
  const [setupOpen, setSetupOpen] = useState(false);

  const applyMeta = useCallback((meta: LlmSettingsMeta | null) => {
    setLlmMock(loadLlmSettings().useMock || Boolean(meta?.server_use_mock));
    const ok = (meta != null && isServerLlmConfigured(meta)) || isLlmConfiguredLocally();
    setLlmConfigured(ok);
    setSetupOpen(!ok);
    setLlmCheckDone(true);
  }, []);

  useEffect(() => {
    void api
      .llmSettings()
      .then(applyMeta)
      .catch(() => applyMeta(null));
  }, [applyMeta]);

  function handleConfigured() {
    setLlmConfigured(true);
    setSetupOpen(false);
    // 保存可能改动 Mock 开关：重新探测，让标注与服务端一致
    void api
      .llmSettings()
      .then(applyMeta)
      .catch(() => {});
  }

  return {
    llmConfigured,
    llmCheckDone,
    llmMock,
    setupOpen,
    setSetupOpen,
    handleConfigured,
  };
}
