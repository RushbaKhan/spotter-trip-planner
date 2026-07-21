import { useEffect, useRef, useState } from "react";
import { searchLocations } from "../api";
import "./AutocompleteInput.css";

interface Props {
  id: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
}

export default function AutocompleteInput({
  id,
  value,
  onChange,
  placeholder,
}: Props) {
  const [suggestions, setSuggestions] = useState<
    { label: string; lat: number; lng: number }[]
  >([]);
  const [open, setOpen] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout>>();
  const wrapperRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleInput = (text: string) => {
    onChange(text);
    clearTimeout(timer.current);
    if (text.length < 2) {
      setSuggestions([]);
      return;
    }
    timer.current = setTimeout(async () => {
      try {
        const results = await searchLocations(text);
        setSuggestions(results);
        setOpen(results.length > 0);
      } catch {
        setSuggestions([]);
      }
    }, 300);
  };

  const select = (label: string) => {
    onChange(label);
    setOpen(false);
    setSuggestions([]);
  };

  return (
    <div className="autocomplete" ref={wrapperRef}>
      <input
        id={id}
        type="text"
        value={value}
        onChange={(e) => handleInput(e.target.value)}
        onFocus={() => suggestions.length > 0 && setOpen(true)}
        placeholder={placeholder}
        autoComplete="off"
      />
      {open && suggestions.length > 0 && (
        <ul className="suggestions">
          {suggestions.map((s, i) => (
            <li key={i} onMouseDown={() => select(s.label)}>
              {s.label}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
