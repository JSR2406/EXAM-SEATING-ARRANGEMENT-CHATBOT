import React, { createContext, useContext, useState, useCallback } from 'react';
import axios from 'axios';

const API_BASE_URL = '/api/v1';

interface Message {
    id: number;
    role: 'user' | 'assistant';
    text: string;
    sentiment?: string | null;
    latency_ms?: number | null;
    tokens?: { prompt: number; completion: number; total: number } | null;
    timestamp: string;
    context_docs?: Array<{ content: string; source?: string }> | null;
    tool_outputs?: any[] | null;
}

interface ChatContextType {
    messages: Message[];
    sessionId: string | null;
    isLoading: boolean;
    isTyping: boolean;
    error: string | null;
    sendMessage: (message: string, useRag?: boolean) => Promise<void>;
    uploadDocument: (file: File) => Promise<{ chunkCount: number; filename: string }>;
    submitFeedback: (messageId: number, rating: number, tags?: string[]) => Promise<void>;
    loadHistory: (sessionId: string) => Promise<void>;
    clearChat: () => void;
}

const ChatContext = createContext<ChatContextType | null>(null);

export const useChatContext = () => {
    const context = useContext(ChatContext);
    if (!context) {
        throw new Error('useChatContext must be used within a ChatProvider');
    }
    return context;
};

interface ChatProviderProps {
    children: React.ReactNode;
}

export const ChatProvider: React.FC<ChatProviderProps> = ({ children }) => {
    const [messages, setMessages] = useState<Message[]>([]);
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [isTyping, setIsTyping] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const sendMessage = useCallback(async (messageText: string, _useRag = false) => {
        try {
            setIsLoading(true);
            setError(null);

            // Add user message immediately for optimistic UI
            const tempUserMessage: Message = {
                id: Date.now(),
                role: 'user',
                text: messageText,
                timestamp: new Date().toISOString(),
            };
            setMessages((prev) => [...prev, tempUserMessage]);
            setIsTyping(true);

            // Send to API
            const response = await axios.post(`${API_BASE_URL}/chat`, {
                message: messageText,
                use_rag: false,
            });

            const data = response.data;

            // Update session ID if new
            if (!sessionId && data.session_id) {
                setSessionId(data.session_id);
            }

            // Add assistant message
            const assistantMessage: Message = {
                id: data.message_id,
                role: 'assistant',
                text: data.answer,
                sentiment: data.sentiment,
                latency_ms: data.latency_ms,
                tokens: data.tokens,
                timestamp: new Date().toISOString(),
                context_docs: data.context_docs,
                tool_outputs: data.tool_outputs,
            };

            setMessages((prev) => [...prev, assistantMessage]);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to send message');
            // Remove the optimistic user message on error
            setMessages((prev) => prev.slice(0, -1));
        } finally {
            setIsLoading(false);
            setIsTyping(false);
        }
    }, [sessionId]);

    const uploadDocument = useCallback(async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);

        try {
            setIsLoading(true);
            setError(null);

            const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });

            return {
                chunkCount: response.data.chunk_count,
                filename: response.data.filename,
            };
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to upload document');
            throw err;
        } finally {
            setIsLoading(false);
        }
    }, []);

    const submitFeedback = useCallback(async (messageId: number, rating: number, tags?: string[]) => {
        try {
            await axios.post(`${API_BASE_URL}/feedback`, {
                message_id: messageId,
                rating,
                tags,
            });
        } catch (err: any) {
            console.error('Failed to submit feedback:', err);
        }
    }, []);

    const loadHistory = useCallback(async (sid: string) => {
        try {
            setIsLoading(true);
            setError(null);

            const response = await axios.get(`${API_BASE_URL}/history/${sid}`);
            setMessages(response.data.messages);
            setSessionId(sid);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Failed to load history');
        } finally {
            setIsLoading(false);
        }
    }, []);

    const clearChat = useCallback(() => {
        setMessages([]);
        setSessionId(null);
        setError(null);
    }, []);

    return (
        <ChatContext.Provider
            value={{
                messages,
                sessionId,
                isLoading,
                isTyping,
                error,
                sendMessage,
                uploadDocument,
                submitFeedback,
                loadHistory,
                clearChat,
            }}
        >
            {children}
        </ChatContext.Provider>
    );
};

export default ChatContext;
