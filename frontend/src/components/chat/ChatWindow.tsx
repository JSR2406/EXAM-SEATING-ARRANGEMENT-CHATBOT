import React, { useRef, useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowDown } from 'lucide-react';
import { cn } from '../../lib/utils';
import { staggerContainerVariants } from '../../lib/animations';
import MessageBubble from './MessageBubble';
import { TypingIndicator } from '../ui/TypingIndicator';
import { ChatListSkeleton } from '../ui/Skeleton';

interface Message {
    id: number;
    role: 'user' | 'assistant';
    text: string;
    sentiment?: string | null;
    timestamp: string;
    context_docs?: Array<{ content: string; source?: string }> | null;
}

interface ChatWindowProps {
    messages: Message[];
    isLoading?: boolean;
    isTyping?: boolean;
    onFeedback?: (messageId: number, rating: number) => void;
    className?: string;
}

export const ChatWindow: React.FC<ChatWindowProps> = ({
    messages,
    isLoading = false,
    isTyping = false,
    onFeedback,
    className,
}) => {
    const containerRef = useRef<HTMLDivElement>(null);
    const bottomRef = useRef<HTMLDivElement>(null);
    const [showScrollButton, setShowScrollButton] = useState(false);
    const [autoScroll, setAutoScroll] = useState(true);

    // Auto-scroll to bottom when new messages arrive
    useEffect(() => {
        if (autoScroll && bottomRef.current) {
            bottomRef.current.scrollIntoView({ behavior: 'smooth' });
        }
    }, [messages, isTyping, autoScroll]);

    // Handle scroll to detect if user scrolled up
    const handleScroll = () => {
        if (!containerRef.current) return;

        const { scrollTop, scrollHeight, clientHeight } = containerRef.current;
        const isNearBottom = scrollHeight - scrollTop - clientHeight < 100;

        setShowScrollButton(!isNearBottom);
        setAutoScroll(isNearBottom);
    };

    // Scroll to bottom button click
    const scrollToBottom = () => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
        setAutoScroll(true);
    };

    // Group messages by date
    const groupMessagesByDate = (msgs: Message[]) => {
        const groups: { date: string; messages: Message[] }[] = [];
        let currentDate = '';

        msgs.forEach((msg) => {
            const msgDate = new Date(msg.timestamp).toLocaleDateString();
            if (msgDate !== currentDate) {
                currentDate = msgDate;
                groups.push({ date: msgDate, messages: [msg] });
            } else {
                groups[groups.length - 1].messages.push(msg);
            }
        });

        return groups;
    };

    const messageGroups = groupMessagesByDate(messages);

    if (isLoading && messages.length === 0) {
        return (
            <div className={cn('flex-1 overflow-y-auto p-4', className)}>
                <ChatListSkeleton count={5} />
            </div>
        );
    }

    return (
        <div className={cn('relative flex-1 overflow-hidden', className)}>
            {/* Messages container */}
            <div
                ref={containerRef}
                onScroll={handleScroll}
                className="h-full overflow-y-auto px-4 py-6 space-y-6 scroll-smooth"
            >
                {/* Empty state */}
                {messages.length === 0 && !isLoading && (
                    <motion.div
                        className="flex flex-col items-center justify-center h-full text-center"
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2 }}
                    >
                        <div className="w-16 h-16 rounded-full bg-gradient-to-br from-primary-500/20 to-purple-500/20 flex items-center justify-center mb-4">
                            <span className="text-3xl">💬</span>
                        </div>
                        <h3 className="text-lg font-semibold text-white mb-2">
                            Start a conversation
                        </h3>
                        <p className="text-sm text-slate-400 max-w-sm">
                            Send a non-sensitive message to preview the conversational interface.
                            No AI provider, documents or exam seating allocation are enabled.
                        </p>
                    </motion.div>
                )}

                {/* Message groups */}
                <AnimatePresence mode="popLayout">
                    {messageGroups.map((group) => (
                        <motion.div
                            key={group.date}
                            variants={staggerContainerVariants}
                            initial="hidden"
                            animate="visible"
                            className="space-y-4"
                        >
                            {/* Date separator */}
                            <div className="flex items-center gap-4 py-2">
                                <div className="flex-1 h-px bg-dark-700/50" />
                                <span className="text-xs text-slate-500 font-medium">
                                    {group.date === new Date().toLocaleDateString()
                                        ? 'Today'
                                        : group.date}
                                </span>
                                <div className="flex-1 h-px bg-dark-700/50" />
                            </div>

                            {/* Messages */}
                            {group.messages.map((message, index) => (
                                <MessageBubble
                                    key={message.id}
                                    message={message}
                                    onFeedback={onFeedback}
                                    isLatest={
                                        index === group.messages.length - 1 &&
                                        group === messageGroups[messageGroups.length - 1] &&
                                        isTyping
                                    }
                                />
                            ))}
                        </motion.div>
                    ))}
                </AnimatePresence>

                {/* Typing indicator */}
                <AnimatePresence>
                    {isTyping && (
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -10 }}
                        >
                            <TypingIndicator />
                        </motion.div>
                    )}
                </AnimatePresence>

                {/* Scroll anchor */}
                <div ref={bottomRef} />
            </div>

            {/* Scroll to bottom button */}
            <AnimatePresence>
                {showScrollButton && (
                    <motion.button
                        className={cn(
                            'absolute bottom-4 right-4',
                            'p-2.5 rounded-full',
                            'bg-dark-700/90 backdrop-blur-sm border border-dark-600',
                            'shadow-lg hover:bg-dark-600 transition-colors',
                            'focus:outline-none focus:ring-2 focus:ring-primary-500'
                        )}
                        onClick={scrollToBottom}
                        initial={{ opacity: 0, scale: 0.8, y: 20 }}
                        animate={{ opacity: 1, scale: 1, y: 0 }}
                        exit={{ opacity: 0, scale: 0.8, y: 20 }}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                    >
                        <ArrowDown className="w-5 h-5 text-slate-300" />
                    </motion.button>
                )}
            </AnimatePresence>
        </div>
    );
};

export default ChatWindow;
