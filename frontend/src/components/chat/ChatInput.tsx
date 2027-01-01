import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Mic, MicOff, Paperclip, Sparkles } from 'lucide-react';
import { cn } from '../../lib/utils';
import { slideInFromBottom, scaleIn } from '../../lib/animations';
import Button from '../ui/Button';

interface ChatInputProps {
    onSend: (message: string) => void;
    onVoiceStart?: () => void;
    onVoiceStop?: () => void;
    onFileUpload?: (file: File) => void;
    isLoading?: boolean;
    isRecording?: boolean;
    placeholder?: string;
    suggestions?: string[];
    className?: string;
}

export const ChatInput: React.FC<ChatInputProps> = ({
    onSend,
    onVoiceStart,
    onVoiceStop,
    onFileUpload,
    isLoading = false,
    isRecording = false,
    placeholder = 'Type your message...',
    suggestions = [],
    className,
}) => {
    const [message, setMessage] = useState('');
    const [isFocused, setIsFocused] = useState(false);
    const textareaRef = useRef<HTMLTextAreaElement>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);

    // Auto-resize textarea
    useEffect(() => {
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto';
            textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
        }
    }, [message]);

    const handleSend = () => {
        if (message.trim() && !isLoading) {
            onSend(message.trim());
            setMessage('');
            if (textareaRef.current) {
                textareaRef.current.style.height = 'auto';
            }
        }
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    const handleVoiceClick = () => {
        if (isRecording) {
            onVoiceStop?.();
        } else {
            onVoiceStart?.();
        }
    };

    const handleFileClick = () => {
        fileInputRef.current?.click();
    };

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (file) {
            onFileUpload?.(file);
            e.target.value = '';
        }
    };

    const handleSuggestionClick = (suggestion: string) => {
        setMessage(suggestion);
        textareaRef.current?.focus();
    };

    return (
        <motion.div
            className={cn('relative', className)}
            variants={slideInFromBottom}
            initial="hidden"
            animate="visible"
        >
            {/* Quick suggestions */}
            <AnimatePresence>
                {suggestions.length > 0 && message === '' && (
                    <motion.div
                        className="flex flex-wrap gap-2 mb-3"
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: 10 }}
                    >
                        {suggestions.map((suggestion, i) => (
                            <motion.button
                                key={suggestion}
                                onClick={() => handleSuggestionClick(suggestion)}
                                className={cn(
                                    'px-3 py-1.5 rounded-full text-sm',
                                    'bg-dark-700/50 border border-dark-600',
                                    'text-slate-300 hover:text-white',
                                    'hover:bg-dark-600 hover:border-primary-500/30',
                                    'transition-all duration-200'
                                )}
                                variants={scaleIn}
                                initial="hidden"
                                animate="visible"
                                whileHover="hover"
                                whileTap="tap"
                                transition={{ delay: i * 0.05 }}
                            >
                                <Sparkles className="w-3 h-3 inline-block mr-1.5 text-primary-400" />
                                {suggestion}
                            </motion.button>
                        ))}
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Main input container */}
            <div
                className={cn(
                    'relative flex items-end gap-2 p-3',
                    'bg-dark-800/80 backdrop-blur-xl rounded-2xl',
                    'border transition-all duration-200',
                    isFocused
                        ? 'border-primary-500/50 shadow-glow'
                        : 'border-dark-600 hover:border-dark-500'
                )}
            >
                {/* File upload button */}
                {onFileUpload && (
                    <>
                        <input
                            type="file"
                            ref={fileInputRef}
                            onChange={handleFileChange}
                            accept=".txt,.md,.csv"
                            className="hidden"
                        />
                        <button
                            onClick={handleFileClick}
                            className={cn(
                                'p-2 rounded-xl text-slate-400',
                                'hover:text-white hover:bg-white/5',
                                'transition-colors'
                            )}
                            title="Upload file"
                        >
                            <Paperclip className="w-5 h-5" />
                        </button>
                    </>
                )}

                {/* Textarea */}
                <div className="flex-1 relative">
                    <textarea
                        ref={textareaRef}
                        maxLength={1000}
                        value={message}
                        onChange={(e) => setMessage(e.target.value)}
                        onKeyDown={handleKeyDown}
                        onFocus={() => setIsFocused(true)}
                        onBlur={() => setIsFocused(false)}
                        placeholder={placeholder}
                        disabled={isLoading}
                        rows={1}
                        className={cn(
                            'w-full bg-transparent text-white resize-none',
                            'placeholder:text-slate-500',
                            'focus:outline-none',
                            'max-h-[200px] overflow-y-auto',
                            'scrollbar-thin scrollbar-thumb-dark-600'
                        )}
                    />
                </div>

                {/* Voice button */}
                {onVoiceStart && (
                    <motion.button
                        onClick={handleVoiceClick}
                        className={cn(
                            'relative p-2.5 rounded-xl transition-colors',
                            isRecording
                                ? 'text-red-400 bg-red-500/20'
                                : 'text-slate-400 hover:text-white hover:bg-white/5'
                        )}
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                    >
                        {isRecording ? (
                            <>
                                {/* Recording pulse effect */}
                                <motion.span
                                    className="absolute inset-0 rounded-xl bg-red-500/30"
                                    animate={{
                                        scale: [1, 1.2, 1],
                                        opacity: [0.5, 0, 0.5],
                                    }}
                                    transition={{
                                        duration: 1.5,
                                        repeat: Infinity,
                                    }}
                                />
                                <MicOff className="w-5 h-5 relative z-10" />
                            </>
                        ) : (
                            <Mic className="w-5 h-5" />
                        )}
                    </motion.button>
                )}

                {/* Send button */}
                <Button
                    onClick={handleSend}
                    disabled={!message.trim() || isLoading}
                    isLoading={isLoading}
                    size="icon"
                    variant={message.trim() ? 'primary' : 'secondary'}
                    className={cn(
                        'flex-shrink-0',
                        !message.trim() && 'opacity-50'
                    )}
                >
                    <Send className="w-5 h-5" />
                </Button>
            </div>

            {/* Character count / hint */}
            <div className="flex justify-between items-center mt-2 px-1">
                <span className="text-xs text-slate-500">
                    Press Enter to send, Shift+Enter for new line
                </span>
                {message.length > 0 && (
                    <span className={cn(
                        'text-xs',
                        message.length > 5000 ? 'text-red-400' : 'text-slate-500'
                    )}>
                        {message.length}/10000
                    </span>
                )}
            </div>
        </motion.div>
    );
};

export default ChatInput;
