/**
 * API Proxy Route - Proxies requests to the Flask backend
 *
 * This is needed because Next.js standalone mode doesn't support rewrites at runtime.
 * Uses axiosServer for server-side HTTP requests.
 */

import { NextRequest, NextResponse } from "next/server";
import { axiosServer } from "@/services/http";
import type { AxiosError } from "axios";

type RouteParams = {
  params: Promise<{ path: string[] }>;
};

/**
 * Extracts relevant headers from the original request to forward to the backend
 */
const getProxyHeaders = (request: NextRequest): Record<string, string> => {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  // Forwards the Authorization header if present
  const authHeader = request.headers.get("Authorization");
  if (authHeader) {
    headers["Authorization"] = authHeader;
  }

  return headers;
};

export async function GET(
  request: NextRequest,
  context: RouteParams,
): Promise<NextResponse> {
  const { path } = await context.params;
  const apiPath = path.join("/");
  const searchParams = request.nextUrl.searchParams.toString();
  const url = `/api/${apiPath}${searchParams ? `?${searchParams}` : ""}`;

  try {
    const response = await axiosServer.get(url, {
      headers: getProxyHeaders(request),
    });

    return NextResponse.json(response.data, { status: response.status });
  } catch (error) {
    const axiosError = error as AxiosError;

    // If the backend responded, return its response
    if (axiosError.response) {
      return NextResponse.json(axiosError.response.data, {
        status: axiosError.response.status,
      });
    }

    // Connection error or timeout
    console.error("Proxy error:", error);
    return NextResponse.json(
      {
        error: "Backend connection failed",
        details: axiosError.message || String(error),
      },
      { status: 502 },
    );
  }
}

export async function POST(
  request: NextRequest,
  context: RouteParams,
): Promise<NextResponse> {
  const { path } = await context.params;
  const apiPath = path.join("/");
  const url = `/api/${apiPath}`;

  try {
    let body = null;
    const contentType = request.headers.get("Content-Type") || "";
    if (contentType.includes("application/json")) {
      try {
        body = await request.json();
      } catch {
        // Empty body is fine for POST actions like dismiss/click
        body = {};
      }
    }

    // Increase timeout for heavy endpoints like analyze-selected
    const isHeavyEndpoint = apiPath.includes("analyze");
    const timeout = isHeavyEndpoint ? 120000 : 30000;

    const response = await axiosServer.post(url, body ?? {}, {
      headers: getProxyHeaders(request),
      timeout,
    });

    return NextResponse.json(response.data, { status: response.status });
  } catch (error) {
    const axiosError = error as AxiosError;

    // If the backend responded, return its response
    if (axiosError.response) {
      return NextResponse.json(axiosError.response.data, {
        status: axiosError.response.status,
      });
    }

    // Connection error or timeout
    console.error("Proxy error:", error);
    return NextResponse.json(
      {
        error: "Backend connection failed",
        details: axiosError.message || String(error),
      },
      { status: 502 },
    );
  }
}

export async function PUT(
  request: NextRequest,
  context: RouteParams,
): Promise<NextResponse> {
  const { path } = await context.params;
  const apiPath = path.join("/");
  const url = `/api/${apiPath}`;

  try {
    const body = await request.json();

    const response = await axiosServer.put(url, body, {
      headers: getProxyHeaders(request),
    });

    return NextResponse.json(response.data, { status: response.status });
  } catch (error) {
    const axiosError = error as AxiosError;

    if (axiosError.response) {
      return NextResponse.json(axiosError.response.data, {
        status: axiosError.response.status,
      });
    }

    console.error("Proxy error:", error);
    return NextResponse.json(
      {
        error: "Backend connection failed",
        details: axiosError.message || String(error),
      },
      { status: 502 },
    );
  }
}

export async function DELETE(
  request: NextRequest,
  context: RouteParams,
): Promise<NextResponse> {
  const { path } = await context.params;
  const apiPath = path.join("/");
  const url = `/api/${apiPath}`;

  try {
    const response = await axiosServer.delete(url, {
      headers: getProxyHeaders(request),
    });

    return NextResponse.json(response.data, { status: response.status });
  } catch (error) {
    const axiosError = error as AxiosError;

    if (axiosError.response) {
      return NextResponse.json(axiosError.response.data, {
        status: axiosError.response.status,
      });
    }

    console.error("Proxy error:", error);
    return NextResponse.json(
      {
        error: "Backend connection failed",
        details: axiosError.message || String(error),
      },
      { status: 502 },
    );
  }
}
