import { useI18n } from "./i18n";

interface DemoModeBannerProps {
  /** Mock LLM 生效（本地勾选或服务端 USE_MOCK_LLM）。 */
  mock: boolean;
}

export function DemoModeBanner({ mock }: DemoModeBannerProps) {
  const { t } = useI18n();
  if (!mock) return null;

  return (
    <div className="demo-mode-banner" role="status">
      <strong>{t("data.demoTitle")}</strong>
      <span>{t("data.demoBody")}</span>
    </div>
  );
}
