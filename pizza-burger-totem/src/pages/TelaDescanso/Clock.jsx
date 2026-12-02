import { useEffect, useState } from "react";

/** Relógio HH:mm que atualiza sozinho a cada segundo. */
export default function Clock({
  locale = "pt-BR",
  className = "text-xl font-bold tabular-nums text-[#121212]",
}) {
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(id);
  }, []);

  const time = now.toLocaleTimeString(locale, {
    hour: "2-digit",
    minute: "2-digit",
  });

  return <span className={className}>{time}</span>;
}
