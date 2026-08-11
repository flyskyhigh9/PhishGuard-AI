import { NextResponse } from "next/server";

const backendUrl = process.env.BACKEND_API_URL ?? "https://phish-guard-ai-veun.vercel.app";

export async function GET() {
  try {
    const response = await fetch(`${backendUrl}/api/v1/ai/probe`, {
      cache: "no-store",
    });
    const payload = await response.json();
    return NextResponse.json(payload, { status: response.status });
  } catch (error) {
    return NextResponse.json(
      {
        provider: "nvidia",
        model: "unknown",
        enabled: false,
        configured: false,
        ready: false,
        status: error instanceof Error ? error.message : "Unknown error",
      },
      { status: 503 },
    );
  }
}
