import React from "react";
import { Drone, PersonStanding as Person, Truck } from "lucide-react";
import type { Frame } from "./main";
export function MapView({ f }: { f: Frame }) {
  const sites: [string, number, number][] = [
    ["Main gate", 205, 255],
    ["Launch pad", 504, 224],
    ["North lot", 344, 83],
    ["Garage", 154, 143],
    ["Warehouse", 408, 156],
    ["Restricted zone", 570, 129],
  ];
  const [, x, y] = sites.find((s) => s[0] === f.location)!;
  return (
    <svg
      className="map"
      viewBox="0 0 720 330"
      role="img"
      aria-label={"Schematic of Westbrook campus at " + f.location}
    >
      <defs>
        <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse">
          <path d="M30 0H0V30" fill="none" stroke="#a0c6d1" opacity=".09" />
        </pattern>
        <pattern id="roof" width="8" height="8" patternUnits="userSpaceOnUse">
          <rect width="8" height="8" fill="#38474d" />
          <path d="M0 0V8" stroke="#56636a" strokeWidth="2" />
        </pattern>
        <radialGradient id="halo">
          <stop stopColor="#bbfa57" stopOpacity=".42" />
          <stop offset="1" stopColor="#bbfa57" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="720" height="330" fill="#19272b" />
      {Array.from({ length: 260 }, (_, i) => {
        const a = (i * 147.15) % 720,
          b = (i * i * 5.79) % 330;
        return (
          (a < 105 || a > 604 || b < 40 || b > 275) && (
            <circle
              key={i}
              cx={a}
              cy={b}
              r={5 + (i % 11)}
              fill={["#233934", "#28413a", "#20352f"][i % 3]}
            />
          )
        );
      })}
      <path
        d="M-10 307H735M205 310V85Q205 65 225 65H535Q555 65 555 85V233H205M320 233V65"
        stroke="#334044"
        strokeWidth="29"
        fill="none"
      />
      <path
        d="M-10 307H735M205 310V85Q205 65 225 65H535Q555 65 555 85V233H205M320 233V65"
        stroke="#869196"
        strokeDasharray="9 9"
        fill="none"
      />
      <path
        d="M181 269H116V36H592V269H229"
        fill="none"
        stroke="#7e928b"
        strokeDasharray="4 2"
        strokeWidth="2"
      />
      {[
        [132, 57, 46, 133],
        [235, 104, 56, 89],
        [356, 115, 109, 83],
        [492, 100, 39, 59],
      ].map(([a, b, w, h]) => (
        <g key={a}>
          <rect x={a + 7} y={b + 9} width={w} height={h} fill="#101b20" />
          <rect
            x={a}
            y={b}
            width={w}
            height={h}
            fill="url(#roof)"
            stroke="#71818a"
          />
          <rect
            x={a + 9}
            y={b + 9}
            width="16"
            height="16"
            fill="#253239"
            stroke="#708085"
          />
        </g>
      ))}
      {Array.from({ length: 12 }, (_, i) => (
        <path
          key={i}
          d={"M" + (354 + i * 14) + " 80v20h14"}
          fill="none"
          stroke="#758086"
        />
      ))}
      <circle
        cx="504"
        cy="224"
        r="33"
        fill="#29373b"
        stroke="#909e9e"
        strokeWidth="2"
      />
      <text x="494" y="233" fill="#a6afb1" fontSize="27">
        H
      </text>
      <path
        d="M205 255L504 224L344 83Z"
        stroke="#bafe69"
        strokeDasharray="5 6"
        fill="none"
        opacity=".65"
      />
      <rect width="720" height="330" fill="url(#grid)" />
      <circle cx={x} cy={y} r="100" fill="url(#halo)" />
      {[28, 53, 78].map((r) => (
        <circle
          key={r}
          cx={x}
          cy={y}
          r={r}
          stroke="#38c7a5"
          strokeOpacity={16 / r}
          fill="none"
        />
      ))}
      <rect
        x="538"
        y="105"
        width="64"
        height="75"
        stroke="#f0b45c"
        strokeDasharray="4 3"
        fill="#f0b45c20"
      />
      {sites.map(([name, a, b]) => (
        <g key={name}>
          <circle cx={a} cy={b} r="5" fill="#38c7a5" />
          <rect
            x={a - 51}
            y={b - 52}
            width="102"
            height="23"
            rx="5"
            fill="#0c1217"
          />
          <text
            x={a}
            y={b - 36}
            textAnchor="middle"
            fontSize="13"
            fill={name === f.location ? "#38c7a5" : "white"}
          >
            {name}
          </text>
        </g>
      ))}
      <circle cx={x} cy={y} r="20" fill="#38c7a5" />
      <Drone x={x - 13} y={y - 13} size={26} color="#11191a" />
      {f.objects.map((o, i) => (
        <g
          key={o.trackId}
          transform={
            "translate(" +
            (x + 35 + i * 33 + (f.tick % 6) * 5) +
            " " +
            (y + 6) +
            ")"
          }
        >
          <rect
            x="-4"
            y="-6"
            width="30"
            height="29"
            fill="#102035"
            stroke="#81b3ff"
          />
          {o.kind === "person" ? <Person size={21} /> : <Truck size={21} />}
          <text y="-10" fontSize="14" fill="white">
            {o.trackId}
          </text>
        </g>
      ))}
      <text x="663" y="51" fill="white" fontSize="13">
        N
      </text>
      <path d="M668 58l-8 24 8-5 8 5Z" fill="white" />
    </svg>
  );
}
