import { useEffect, useRef, useState, useCallback } from "react";
import { SwarmState, TaskSpec, LogEntry, createInitialSwarmState, applyStatePatch } from "../types/codetest";
import { codetestApi, getApiBaseUrl } from "./api";

export type ConnectionStatus = "idle" | "connecting" | "open" | "closed" | "error";

const INITIAL_RECONNECT_DELAY_MS = 1000;
const MAX_RECONNECT_DELAY_MS = 15000;
const REST_POLL_INTERVAL_MS = 3000;

export function useSwarmSocket(runId: string | null, task?: TaskSpec) {
  const [state, setState] = useState<SwarmState>(() => createInitialSwarmState(task));
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>("idle");
  const [isPolling, setIsPolling] = useState(false);

  const socketRef = useRef<WebSocket | null>(null);
  const attemptsRef = useRef(0);
  const shouldReconnectRef = useRef(true);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const pollIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const stateRef = useRef(state);

  useEffect(() => {
    stateRef.current = state;
  }, [state]);

  const getWsUrl = useCallback((id: string) => {
    const apiBase = getApiBaseUrl();
    let wsBase = apiBase.replace(/^http/, "ws");
    return `${wsBase}/api/codetest/run/${id}/stream`;
  }, []);

  const stopPolling = useCallback(() => {
    if (pollIntervalRef.current) {
      clearInterval(pollIntervalRef.current);
      pollIntervalRef.current = null;
    }
    setIsPolling(false);
  }, []);

  const startPolling = useCallback((id: string) => {
    if (pollIntervalRef.current) return;
    setIsPolling(true);

    const poll = async () => {
      try {
        const updatedState = await codetestApi.getRun(id);
        setState(updatedState);
        if (updatedState.status && updatedState.status !== "running") {
          shouldReconnectRef.current = false;
          stopPolling();
          if (socketRef.current) {
            socketRef.current.close();
          }
        }
      } catch (err) {
        console.error("Failed to poll run state:", err);
      }
    };

    poll();
    pollIntervalRef.current = setInterval(poll, REST_POLL_INTERVAL_MS);
  }, [stopPolling]);

  const handleMessage = useCallback((event: MessageEvent) => {
    try {
      const payload = JSON.parse(event.data);
      if (payload.type === "state" && payload.state) {
        const newState = payload.state as SwarmState;
        setState(newState);
        if (newState.status && newState.status !== "running") {
          shouldReconnectRef.current = false;
          stopPolling();
        }
        return;
      }

      setState((prev) => {
        let next = prev;
        if (payload.patch) {
          next = applyStatePatch(next, payload.patch);
        }
        if (payload.log) {
          const logs = payload.patch?.logs ? next.logs : [...next.logs, payload.log as LogEntry];
          next = { ...next, logs };
        }
        if (next.status && next.status !== "running") {
          shouldReconnectRef.current = false;
          stopPolling();
        }
        return next;
      });
    } catch (err) {
      console.error("Failed to parse swarm WS message:", err, event.data);
    }
  }, [stopPolling]);

  const connectWsRef = useRef<(() => void) | null>(null);

  const reconnect = useCallback(() => {
    if (!runId) return;
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    attemptsRef.current = 0;
    shouldReconnectRef.current = true;
    if (socketRef.current) {
      const sock = socketRef.current;
      socketRef.current = null;
      if (sock.readyState === WebSocket.OPEN || sock.readyState === WebSocket.CONNECTING) {
        sock.close();
      }
    }
    connectWsRef.current?.();
  }, [runId]);

  useEffect(() => {
    if (!runId) {
      setConnectionStatus("idle");
      stopPolling();
      return undefined;
    }

    let isMounted = true;
    shouldReconnectRef.current = true;
    attemptsRef.current = 0;

    if (task) {
      setState(createInitialSwarmState(task));
    }

    // First fetch existing state via REST API
    codetestApi.getRun(runId)
      .then((initialRunState) => {
        if (!isMounted) return;
        setState(initialRunState);

        // If run is already completed/done, do not open WebSocket
        if (initialRunState.status && initialRunState.status !== "running") {
          shouldReconnectRef.current = false;
          setConnectionStatus("closed");
          stopPolling();
          return;
        }

        // Run is active, establish WebSocket stream
        connectWs();
      })
      .catch(() => {
        if (!isMounted) return;
        connectWs();
      });

    function connectWs() {
      if (!isMounted || !runId || !shouldReconnectRef.current) return;

      if (socketRef.current) {
        const existing = socketRef.current;
        socketRef.current = null;
        existing.onopen = null;
        existing.onmessage = null;
        existing.onerror = null;
        existing.onclose = null;
        if (existing.readyState === WebSocket.OPEN || existing.readyState === WebSocket.CONNECTING) {
          existing.close();
        }
      }

      setConnectionStatus("connecting");
      const url = getWsUrl(runId);
      const socket = new WebSocket(url);
      socketRef.current = socket;

      socket.onopen = () => {
        if (!isMounted) return;
        attemptsRef.current = 0;
        setConnectionStatus("open");
        stopPolling();
      };

      socket.onmessage = handleMessage;

      socket.onerror = () => {
        if (!isMounted) return;
        setConnectionStatus("error");
      };

      socket.onclose = () => {
        if (!isMounted) return;
        setConnectionStatus("closed");

        const isRunActive = stateRef.current.status === "running" || !stateRef.current.status;
        if (!shouldReconnectRef.current || !isRunActive) {
          stopPolling();
          return;
        }

        startPolling(runId);

        const delay = Math.min(
          INITIAL_RECONNECT_DELAY_MS * Math.pow(2, attemptsRef.current),
          MAX_RECONNECT_DELAY_MS
        );
        attemptsRef.current += 1;

        if (reconnectTimeoutRef.current) {
          clearTimeout(reconnectTimeoutRef.current);
        }

        reconnectTimeoutRef.current = setTimeout(() => {
          if (isMounted && shouldReconnectRef.current) {
            connectWs();
          }
        }, delay);
      };
    }

    connectWsRef.current = connectWs;

    return () => {
      isMounted = false;
      shouldReconnectRef.current = false;
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }
      stopPolling();
      if (socketRef.current) {
        const socket = socketRef.current;
        socketRef.current = null;
        socket.onopen = null;
        socket.onmessage = null;
        socket.onerror = null;
        socket.onclose = null;
        if (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING) {
          socket.close();
        }
      }
    };
  }, [runId, handleMessage, getWsUrl, startPolling, stopPolling, task]);

  return { state, connectionStatus, isPolling, reconnect };
}
