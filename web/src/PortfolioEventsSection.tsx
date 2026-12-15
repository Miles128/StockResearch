/** 组合事件日历：未来 N 天内持仓/自选的财报、解禁日程（用于“今日关注”组合驾驶舱）。 */

import { useEffect, useState } from "react";
import { api, type PortfolioEvents } from "./api";
import { CollapsibleSection } from "./CollapsibleSection";
import { useI18n } from "./i18n";

const EVENT_DAYS = 45;

/** Whole days from today (local, midnight-anchored) until the event date. */
function daysUntil(eventDate: string, today = new Date()): number {
  const target = new Date(`${eventDate}T00:00:00`);
  const anchor = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  return Math.round((target.getTime() - anchor.getTime()) / 86_400_000);
}

export function PortfolioEventsSection({ trigger = "" }: { trigger?: string }) {
  const { t } = useI18n();
  const [events, setEvents] = useState<PortfolioEvents | null>(null);

  useEffect(() => {
    let alive = true;
    api
      .portfolioEvents(EVENT_DAYS)
      .then((data) => {
        if (alive) setEvents(data);
      })
      .catch(() => {
        if (alive) setEvents(null);
      });
    return () => {
      alive = false;
    };
  }, [trigger]);

  const eventSummary =
    events && events.events.length > 0 ? (
      <span className="mono ledger-events-count">{events.events.length}</span>
    ) : undefined;

  return (
    <CollapsibleSection title={t("portfolio.eventsTitle")} summary={eventSummary} defaultCollapsed>
      {events && events.events.length > 0 ? (
        <ul className="ledger-events">
          {events.events.map((ev) => {
            const days = daysUntil(ev.event_date);
            return (
              <li key={`${ev.kind}-${ev.symbol}-${ev.event_date}`} className="ledger-event-row">
                <span className="mono ledger-event-date">{ev.event_date.slice(5)}</span>
                <span className={`ledger-event-kind ${ev.kind}`}>
                  {ev.kind === "earnings"
                    ? t("portfolio.eventsEarnings")
                    : t("portfolio.eventsLockup")}
                </span>
                <span
                  className={`ledger-event-countdown${days <= 3 ? " soon" : ""}`}
                  title={ev.event_date}
                >
                  {days <= 0
                    ? t("portfolio.eventsToday")
                    : days <= 3
                      ? t("portfolio.eventsSoon")
                      : t("portfolio.eventsDaysLeft", { n: String(days) })}
                </span>
                <span className="ledger-event-name" title={ev.detail || ev.name}>
                  {ev.name}
                </span>
                <span className="muted ledger-event-detail">{ev.detail || ""}</span>
              </li>
            );
          })}
        </ul>
      ) : (
        <p className="muted flat-empty">
          {events ? events.message || t("portfolio.eventsEmpty") : t("portfolio.eventsEmpty")}
        </p>
      )}
      {events?.partial && events.message && events.events.length > 0 && (
        <p className="muted ledger-perf-basis">{events.message}</p>
      )}
    </CollapsibleSection>
  );
}
