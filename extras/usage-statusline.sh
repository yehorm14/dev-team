#!/usr/bin/env bash

input="$(cat)"
command -v jq >/dev/null 2>&1 || { echo "status line: install jq (brew install jq)"; exit 0; }

snap="${AUTOPILOT_USAGE_FILE:-$HOME/.claude/usage-snapshot.json}"
printf '%s' "$input" | jq -c 'select(.rate_limits.five_hour != null)
  | {five_hour: .rate_limits.five_hour, seven_day: (.rate_limits.seven_day // null), written_at: now | floor}' \
  > "$snap.tmp" 2>/dev/null && [ -s "$snap.tmp" ] && mv "$snap.tmp" "$snap" || rm -f "$snap.tmp"

printf '%s' "$input" | jq -r '
  def bar($p): ($p / 12.5 | floor) as $n
    | ([range(0; $n)] | map("▓") | join("")) + ([range($n; 8)] | map("░") | join(""));
  def col($p): if $p >= 85 then "\u001b[31m" elif $p >= 60 then "\u001b[33m" else "\u001b[32m" end;
  def rst: "\u001b[0m";
  def dim: "\u001b[2m";
  def left($t): ($t - now) as $s | if $s <= 0 then "now"
      else (($s / 3600 | floor) | tostring) + "h" + ((($s % 3600) / 60 | floor) | tostring | if length == 1 then "0" + . else . end) end;

  (.model.display_name // "Claude") as $model
  | (.context_window.used_percentage // null) as $ctx
  | (.rate_limits.five_hour // null) as $h
  | (.rate_limits.seven_day // null) as $w
  | [
      $model,
      (if $ctx != null then "ctx \($ctx | floor)%" else empty end),
      (if $h != null then
         ($h.used_percentage | floor) as $p
         | col($p) + "5h " + bar($p) + " \($p)%" + rst
           + dim + " ↻ " + ($h.resets_at | strflocaltime("%H:%M")) + " (" + left($h.resets_at) + ")" + rst
       else dim + "5h --" + rst end),
      (if $w != null then
         ($w.used_percentage | floor) as $p
         | col($p) + "wk " + bar($p) + " \($p)%" + rst
           + dim + " ↻ " + ($w.resets_at | strflocaltime("%a %H:%M")) + rst
       else dim + "wk --" + rst end),
      (if $w != null then
         ((604800 - ($w.resets_at - now)) / 604800 * 100) as $elapsed
         | ($w.used_percentage - $elapsed | floor) as $d
         | (if $d > 10 then "\u001b[31m" elif $d > 0 then "\u001b[33m" else "\u001b[32m" end)
           + "pace " + (if $d > 0 then "+" else "" end) + "\($d)%" + rst
       else empty end)
    ]
  | join(" · ")
' 2>/dev/null || echo "status line: could not read session data"
