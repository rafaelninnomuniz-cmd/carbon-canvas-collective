import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useRouterState } from "@tanstack/react-router";
import { pageMetadata } from "@/lib/page-metadata";
import { zh } from "@/lib/zh";

export type Lang = "pt" | "en" | "zh";
type Ctx = { lang: Lang; setLang: (l: Lang) => void };
const LangContext = createContext<Ctx>({ lang: "pt", setLang: () => {} });

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>("pt");
  const pathname = useRouterState({ select: (state) => state.location.pathname });
  useEffect(() => {
    const saved = window.localStorage.getItem("lang");
    if (saved === "en" || saved === "pt" || saved === "zh") setLangState(saved);
  }, []);
  useEffect(() => {
    document.documentElement.lang = lang === "en" ? "en" : lang === "zh" ? "zh-CN" : "pt-BR";
    const metadata = pageMetadata[pathname]?.[lang];
    if (!metadata) return;
    const [title, description, socialTitle, socialDescription] = metadata;
    document.title = title;
    const tags = [
      ["name", "description", description],
      ["property", "og:title", socialTitle],
      ["property", "og:description", socialDescription],
      ["name", "twitter:title", socialTitle],
      ["name", "twitter:description", socialDescription],
      ["property", "og:locale", lang === "en" ? "en_US" : lang === "zh" ? "zh_CN" : "pt_BR"],
    ];
    for (const [attribute, key, content] of tags) {
      let tag = document.head.querySelector<HTMLMetaElement>(`meta[${attribute}="${key}"]`);
      if (!tag) {
        tag = document.createElement("meta");
        tag.setAttribute(attribute, key);
        document.head.appendChild(tag);
      }
      tag.content = content;
    }
  }, [lang, pathname]);
  const setLang = (l: Lang) => {
    setLangState(l);
    window.localStorage.setItem("lang", l);
  };
  return <LangContext.Provider value={{ lang, setLang }}>{children}</LangContext.Provider>;
}

/** Returns lang plus t(pt, en); Chinese is looked up from the English text, falling back to English. */
export function useLang() {
  const { lang, setLang } = useContext(LangContext);
  const t = <T,>(pt: T, en: T): T => {
    if (lang === "pt") return pt;
    if (lang === "zh" && typeof en === "string") return (zh[en] ?? en) as T;
    return en;
  };
  return { lang, setLang, t };
}
