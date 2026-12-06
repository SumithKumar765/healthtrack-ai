import {
  Activity,
  AlertCircle,
  Brain,
  Cloud,
  Droplet,
  Flame,
  Flower2,
  HeartPulse,
  ShieldAlert,
  Thermometer,
  Wind,
  Zap,
} from "lucide-react";

const ICON_MAP = {
  thermometer: Thermometer,
  zap: Zap,
  flower: Flower2,
  droplet: Droplet,
  wind: Wind,
  activity: Activity,
  lungs: Wind,
  alert: AlertCircle,
  flame: Flame,
  cloud: Cloud,
  brain: Brain,
  heart: HeartPulse,
  shield: ShieldAlert,
};

export default function ConditionIcon({ name, className = "w-7 h-7" }) {
  const Icon = ICON_MAP[name] || Activity;
  return <Icon className={className} aria-hidden="true" />;
}