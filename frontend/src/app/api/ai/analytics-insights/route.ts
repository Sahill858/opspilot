
import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  try {
    const token = request.cookies.get("opspilot_token")?.value;
    const apiUrl = process.env.OPSPILOT_API_URL;

    if (!token) {
      return NextResponse.json(
        { detail: "Authentication required" },
        { status: 401 }
      );
    }

    if (!apiUrl) {
      return NextResponse.json(
        { detail: "API configuration is missing" },
        { status: 500 }
      );
    }

    const response = await fetch(
      `${apiUrl}/ai/analytics-insights`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        cache: "no-store",
      }
    );

    const data = await response.json();

    return NextResponse.json(data, {
      status: response.status,
    });
  } catch (error) {
    console.error("AI analytics insights error:", error);

    return NextResponse.json(
      { detail: "Unable to generate analytics insights" },
      { status: 500 }
    );
  }
}
