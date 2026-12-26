// Days and times as the calendar's store writes them: "2026-12-28" and "2026-12-28 10:00", always local.
import { clock } from "../dom.js";

const two = number => String(number).padStart(2, "0");
export const iso = date => `${date.getFullYear()}-${two(date.getMonth() + 1)}-${two(date.getDate())}`;
export const at = said => new Date(said.length > 10 ? said.replace(" ", "T") : `${said}T12:00`);  // a whole day is held at its noon
export const plus = (day, days) => { const date = at(day.slice(0, 10)); date.setDate(date.getDate() + days); return iso(date); };
export const today = () => iso(new Date());
export const timed = item => item.start.length > 10;
export const minutes = said => Number(said.slice(11, 13)) * 60 + Number(said.slice(14, 16));
export const hour = total => `${two(Math.floor(total / 60))}:${two(total % 60)}`;
export const say = (day, how) => at(day).toLocaleDateString([], how);

// The week starts on the day it does where the user is.
const locale = new Intl.Locale(navigator.language), week = locale.getWeekInfo?.() || locale.weekInfo;
export const weekStart = day => plus(day, -((at(day).getDay() - (week?.firstDay ?? 7) + 7) % 7));
export const days = (first, count) => Array.from({ length: count }, (_, number) => plus(first, number));

// An event with a time and no end is given an hour, so it can be drawn. ends() may fall on a later day.
export function ends(item) {
  if (item.end) return item.end;
  if (!timed(item)) return item.start;
  const date = new Date(at(item.start).getTime() + 36e5);
  return `${iso(date)} ${hour(date.getHours() * 60 + date.getMinutes())}`;
}

// Whether any of the item is on this day. One that ends at midnight is not on the day that begins there.
export const covers = (item, day) => item.start.slice(0, 10) <= day && (timed(item) ? ends(item) > `${day} 00:00` || item.start.startsWith(day) : ends(item) >= day);

export function when(item) {  // the times of an event, as a line under its name
  const last = item.end.slice(0, 10), far = last > item.start.slice(0, 10) ? `${say(last, { weekday: "short", day: "numeric", month: "short" })} ` : "";
  if (!timed(item)) return far ? `All day, to ${far.trim()}` : "All day";
  return clock(at(item.start)) + (item.end ? ` to ${far}${clock(at(item.end))}` : "");
}
