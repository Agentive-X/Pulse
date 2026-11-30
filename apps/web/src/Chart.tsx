import type { AnalysisResponse } from "./api";

type ChartProps = {
  type: AnalysisResponse["chart_type"];
  unit: AnalysisResponse["chart_unit"];
  title: string;
  series: AnalysisResponse["series"];
};

const WIDTH = 760;
const HEIGHT = 260;
const LEFT = 58;
const RIGHT = 20;
const TOP = 18;
const BOTTOM = 42;

function formatValue(value: number, unit: ChartProps["unit"]): string {
  return unit === "usd"
    ? new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
        maximumFractionDigits: 0,
      }).format(value)
    : `${value.toFixed(1)}%`;
}

export function Chart({ type, unit, title, series }: ChartProps) {
  if (type === "none" || series.length === 0) {
    return <p className="chart-empty">This metric is summarized above.</p>;
  }

  const values = series.map((point) => point.value);
  const minimum = Math.min(0, ...values);
  const maximum = Math.max(...values);
  const range = maximum - minimum || 1;
  const plotWidth = WIDTH - LEFT - RIGHT;
  const plotHeight = HEIGHT - TOP - BOTTOM;
  const x = (index: number) =>
    LEFT + (series.length === 1 ? plotWidth / 2 : (index * plotWidth) / (series.length - 1));
  const y = (value: number) => TOP + ((maximum - value) / range) * plotHeight;
  const linePoints = series.map((point, index) => `${x(index)},${y(point.value)}`).join(" ");
  const barWidth = Math.min(54, plotWidth / series.length / 2);
  const labelIndexes = series
    .map((_, index) => index)
    .filter((index) => series.length <= 6 || index % 3 === 0 || index === series.length - 1);

  return (
    <div className="chart-wrap">
      <svg
        className="chart"
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        role="img"
        aria-label={`${title} chart`}
      >
        <title>{title}</title>
        <line
          x1={LEFT}
          y1={HEIGHT - BOTTOM}
          x2={WIDTH - RIGHT}
          y2={HEIGHT - BOTTOM}
          className="chart-axis"
        />
        {type === "line" ? (
          <>
            <polyline points={linePoints} className="chart-line" />
            {series.map((point, index) => (
              <circle
                key={point.label}
                cx={x(index)}
                cy={y(point.value)}
                r="4"
                className="chart-dot"
              >
                <title>{`${point.label}: ${formatValue(point.value, unit)}`}</title>
              </circle>
            ))}
          </>
        ) : (
          series.map((point, index) => {
            const barHeight = (point.value / (maximum || 1)) * plotHeight;
            return (
              <rect
                key={point.label}
                x={x(index) - barWidth / 2}
                y={HEIGHT - BOTTOM - barHeight}
                width={barWidth}
                height={barHeight}
                rx="4"
                className="chart-bar"
              >
                <title>{`${point.label}: ${formatValue(point.value, unit)}`}</title>
              </rect>
            );
          })
        )}
        {labelIndexes.map((index) => (
          <text
            key={series[index].label}
            x={x(index)}
            y={HEIGHT - 14}
            textAnchor="middle"
            className="chart-label"
          >
            {series[index].label}
          </text>
        ))}
        <text x="8" y={TOP + 4} className="chart-value">
          {formatValue(maximum, unit)}
        </text>
      </svg>
    </div>
  );
}
