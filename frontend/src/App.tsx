import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    MessageSquare,
    Mic,
    BarChart3,
    Settings,
    Menu,
    X,
    PlusCircle,
    FileText,
    Sparkles,
    Upload,
    TrendingUp,
    Users,
    Clock
} from 'lucide-react';
import { Toaster, toast } from 'sonner';
import { cn } from './lib/utils';
import { sidebarVariants, fadeInScale } from './lib/animations';
import { ChatProvider, useChatContext } from './contexts/ChatContext';
import ChatWindow from './components/chat/ChatWindow';
import ChatInput from './components/chat/ChatInput';
import { Card, CardHeader, CardTitle, CardContent } from './components/ui/Card';
import { Badge } from './components/ui/Badge';
import Button from './components/ui/Button';
import Switch from './components/ui/Switch';
import Slider from './components/ui/Slider';
import FileDropZone from './components/ui/FileDropZone';
import { ThemeToggleWithLabel } from './components/ui/ThemeToggle';
import { WaveformVisualizer } from './components/voice/VoiceButton';

type Tab = 'chat' | 'voice' | 'analytics' | 'settings';

const navItems = [
    { id: 'chat' as Tab, icon: MessageSquare, label: 'Chat' },
    { id: 'voice' as Tab, icon: Mic, label: 'Voice' },
    { id: 'analytics' as Tab, icon: BarChart3, label: 'Analytics' },
    { id: 'settings' as Tab, icon: Settings, label: 'Settings' },
];

const quickSuggestions = [
    'What is this prototype?',
    'Does seating allocation exist?',
];

// Chat Page Component
const ChatPage: React.FC = () => {
    const {
        messages,
        isLoading,
        isTyping,
        error,
        sendMessage
    } = useChatContext();

    return (
        <div className="flex flex-col h-full">
            {/* Error banner */}
            <AnimatePresence>
                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -20 }}
                        className="bg-red-500/20 text-red-400 text-sm px-4 py-2 border-b border-red-500/30"
                    >
                        {error}
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Chat messages */}
            <ChatWindow
                messages={messages}
                isLoading={isLoading}
                isTyping={isTyping}
                className="flex-1"
            />

            {/* Input area */}
            <div className="p-4 border-t border-dark-700/50 bg-dark-900/50 backdrop-blur-xl">
                <ChatInput
                    onSend={sendMessage}
                    isLoading={isLoading}
                    suggestions={messages.length === 0 ? quickSuggestions : []}
                    placeholder="Try a non-sensitive demo message (max 1,000 characters)"
                />
            </div>


        </div>
    );
};

import VoiceChat from './components/voice/VoiceChat';

// Voice Page Component
const VoicePage: React.FC = () => {
    return <VoiceChat />;
};

// Analytics Page with cards
const AnalyticsPage: React.FC = () => {
    const stats = [
        { label: 'Total Messages', value: '—', icon: MessageSquare, color: 'text-primary-400' },
        { label: 'Sessions', value: '—', icon: Users, color: 'text-cyan-400' },
        { label: 'Avg Response Time', value: '—', icon: Clock, color: 'text-amber-400' },
        { label: 'Satisfaction Rate', value: '—', icon: TrendingUp, color: 'text-emerald-400' },
    ];

    return (
        <motion.div
            className="p-6 space-y-6 overflow-y-auto"
            variants={fadeInScale}
            initial="hidden"
            animate="visible"
        >
            <div className="flex items-center justify-between">
                <h2 className="text-2xl font-bold gradient-text">Analytics Dashboard</h2>
                <Badge variant="info">Live Data</Badge>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {stats.map((stat, i) => (
                    <motion.div
                        key={stat.label}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: i * 0.1 }}
                    >
                        <Card variant="glass" hover padding="lg">
                            <div className="flex items-start justify-between">
                                <div>
                                    <p className="text-sm text-slate-400 mb-1">{stat.label}</p>
                                    <p className="text-3xl font-bold text-white">{stat.value}</p>
                                </div>
                                <div className={cn('p-2 rounded-xl bg-dark-700/50', stat.color)}>
                                    <stat.icon className="w-5 h-5" />
                                </div>
                            </div>
                        </Card>
                    </motion.div>
                ))}
            </div>

            {/* Placeholder for charts */}
            <Card variant="glass" padding="lg">
                <CardHeader>
                    <CardTitle>Conversation Trends</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="h-64 flex items-center justify-center text-slate-500">
                        <div className="text-center">
                            <BarChart3 className="w-12 h-12 mx-auto mb-3 opacity-50" />
                            <p>Charts will appear after more conversations</p>
                        </div>
                    </div>
                </CardContent>
            </Card>

            {/* Sentiment Distribution */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Card variant="glass" padding="lg">
                    <CardHeader>
                        <CardTitle>Sentiment Distribution</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-3">
                            {['Positive', 'Neutral', 'Negative'].map((sentiment, i) => (
                                <div key={sentiment} className="flex items-center gap-3">
                                    <div className="w-20 text-sm text-slate-400">{sentiment}</div>
                                    <div className="flex-1 h-2 bg-dark-700 rounded-full overflow-hidden">
                                        <motion.div
                                            className={cn(
                                                'h-full rounded-full',
                                                i === 0 && 'bg-emerald-500',
                                                i === 1 && 'bg-slate-500',
                                                i === 2 && 'bg-red-500',
                                            )}
                                            initial={{ width: 0 }}
                                            animate={{ width: '0%' }}
                                            transition={{ delay: 0.5 + i * 0.1, duration: 0.5 }}
                                        />
                                    </div>
                                    <div className="w-12 text-sm text-slate-400 text-right">0%</div>
                                </div>
                            ))}
                        </div>
                    </CardContent>
                </Card>

                <Card variant="glass" padding="lg">
                    <CardHeader>
                        <CardTitle>Top Topics</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="flex flex-wrap gap-2">
                            <Badge variant="primary">RAG</Badge>
                            <Badge variant="default">Voice</Badge>
                            <Badge variant="default">Documents</Badge>
                            <Badge variant="default">Help</Badge>
                        </div>
                        <p className="text-sm text-slate-500 mt-4">
                            Topics will be extracted from conversations
                        </p>
                    </CardContent>
                </Card>
            </div>
        </motion.div>
    );
};

// Settings Page with enhanced controls
const SettingsPage: React.FC = () => {
    const { uploadDocument } = useChatContext();
    const [useRag, setUseRag] = useState(true);
    const [voiceSpeed, setVoiceSpeed] = useState(1);
    const [temperature, setTemperature] = useState(0.7);
    const [isUploading, setIsUploading] = useState(false);

    const handleFileUpload = async (file: File) => {
        setIsUploading(true);
        try {
            const result = await uploadDocument(file);
            toast.success(`Uploaded ${result.filename}`, {
                description: `${result.chunkCount} chunks processed`,
            });
        } catch {
            toast.error('Upload failed');
        } finally {
            setIsUploading(false);
        }
    };

    return (
        <motion.div
            className="p-6 space-y-6 overflow-y-auto max-w-3xl mx-auto"
            variants={fadeInScale}
            initial="hidden"
            animate="visible"
        >
            <h2 className="text-2xl font-bold gradient-text">Settings</h2>

            {/* Document Upload */}
            <Card variant="glass" padding="lg">
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <Upload className="w-5 h-5" />
                        Knowledge Base
                    </CardTitle>
                </CardHeader>
                <CardContent>
                    <p className="text-sm text-slate-400 mb-4">
                        Upload documents to enhance AI responses with your custom knowledge.
                    </p>
                    <FileDropZone
                        onFileDrop={handleFileUpload}
                        isUploading={isUploading}
                    />
                </CardContent>
            </Card>

            {/* AI Settings */}
            <Card variant="glass" padding="lg">
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <Sparkles className="w-5 h-5" />
                        AI Behavior
                    </CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                    <Switch
                        checked={useRag}
                        onChange={setUseRag}
                        label="Use RAG"
                        description="Enhance responses with uploaded documents"
                    />

                    <Slider
                        label="Temperature"
                        value={temperature}
                        onChange={setTemperature}
                        min={0}
                        max={1}
                        step={0.1}
                        valueFormatter={(v) => v.toFixed(1)}
                    />

                    <div className="pt-2 border-t border-dark-700/50">
                        <p className="text-xs text-slate-500">
                            Lower temperature = more focused responses<br />
                            Higher temperature = more creative responses
                        </p>
                    </div>
                </CardContent>
            </Card>

            {/* Voice Settings */}
            <Card variant="glass" padding="lg">
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <Mic className="w-5 h-5" />
                        Voice Settings
                    </CardTitle>
                </CardHeader>
                <CardContent className="space-y-6">
                    <Slider
                        label="Speech Rate"
                        value={voiceSpeed}
                        onChange={setVoiceSpeed}
                        min={0.5}
                        max={2}
                        step={0.25}
                        valueFormatter={(v) => `${v}x`}
                    />

                    <div className="flex items-center gap-4">
                        <span className="text-sm text-slate-400">Voice Preview:</span>
                        <WaveformVisualizer isActive={false} barCount={5} />
                    </div>
                </CardContent>
            </Card>

            {/* Appearance */}
            <Card variant="glass" padding="lg">
                <CardHeader>
                    <CardTitle>Appearance</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                    <ThemeToggleWithLabel />

                    <div className="flex items-center justify-between py-2">
                        <span className="text-sm text-slate-300">Animations</span>
                        <Badge variant="success">Enabled</Badge>
                    </div>
                </CardContent>
            </Card>
        </motion.div>
    );
};

// Main App Component
const AppContent: React.FC = () => {
    const [activeTab, setActiveTab] = useState<Tab>('chat');
    const [sidebarOpen, setSidebarOpen] = useState(true);
    const [documentCount] = useState(0);

    const renderPage = () => {
        switch (activeTab) {
            case 'chat': return <ChatPage />;
            case 'voice': return <VoicePage />;
            case 'analytics': return <AnalyticsPage />;
            case 'settings': return <SettingsPage />;
        }
    };

    return (
        <div className="flex h-screen overflow-hidden">
            {/* Sidebar */}
            <AnimatePresence mode="wait">
                {sidebarOpen && (
                    <motion.aside
                        className="w-64 bg-dark-900/95 backdrop-blur-xl border-r border-dark-700/50 flex flex-col z-20"
                        variants={sidebarVariants}
                        initial="hidden"
                        animate="visible"
                        exit="exit"
                    >
                        {/* Logo */}
                        <div className="p-4 border-b border-dark-700/50">
                            <div className="flex items-center gap-3">
                                <motion.div
                                    className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-purple-600 flex items-center justify-center shadow-lg shadow-primary-500/25"
                                    whileHover={{ scale: 1.05, rotate: 5 }}
                                    transition={{ type: 'spring', stiffness: 400 }}
                                >
                                    <Sparkles className="w-6 h-6 text-white" />
                                </motion.div>
                                <div>
                                    <h1 className="font-bold text-white">Conversational Demo</h1>
                                    <p className="text-xs text-slate-500">RAG-Powered</p>
                                </div>
                            </div>
                        </div>

                        {/* New Chat Button */}
                        <div className="p-3">
                            <Button
                                variant="secondary"
                                className="w-full justify-start"
                                leftIcon={<PlusCircle className="w-4 h-4" />}
                            >
                                New Chat
                            </Button>
                        </div>

                        {/* Navigation */}
                        <nav className="flex-1 px-3 py-2">
                            <div className="space-y-1">
                                {navItems.filter((item) => item.id === 'chat').map((item) => (
                                    <motion.button
                                        key={item.id}
                                        onClick={() => setActiveTab(item.id)}
                                        className={cn(
                                            'w-full flex items-center gap-3 px-3 py-2.5 rounded-xl',
                                            'transition-all duration-200 text-left',
                                            activeTab === item.id
                                                ? 'bg-gradient-to-r from-primary-500 to-purple-600 text-white shadow-lg shadow-primary-500/25'
                                                : 'text-slate-400 hover:text-white hover:bg-white/5'
                                        )}
                                        whileHover={{ x: 4 }}
                                        whileTap={{ scale: 0.98 }}
                                    >
                                        <item.icon className="w-5 h-5" />
                                        <span className="font-medium">{item.label}</span>
                                        {item.id === 'chat' && (
                                            <Badge variant="primary" className="ml-auto text-[10px] px-1.5">
                                                New
                                            </Badge>
                                        )}
                                    </motion.button>
                                ))}
                            </div>
                        </nav>

                        {/* Bottom section */}
                        <div className="p-3 border-t border-dark-700/50 space-y-2">
                            {/* Documents indicator */}
                            <motion.div
                                className="flex items-center gap-2 px-3 py-2 text-sm text-slate-400 rounded-lg hover:bg-white/5 cursor-pointer"
                                whileHover={{ x: 4 }}
                            >
                                <FileText className="w-4 h-4" />
                                <span>{documentCount} documents</span>
                            </motion.div>

                            {/* Theme toggle */}
                            <ThemeToggleWithLabel />
                        </div>
                    </motion.aside>
                )}
            </AnimatePresence>

            {/* Main content */}
            <main className="flex-1 flex flex-col overflow-hidden bg-mesh">
                {/* Header */}
                <header className="flex items-center justify-between px-4 py-3 border-b border-dark-700/50 bg-dark-900/50 backdrop-blur-xl">
                    <div className="flex items-center gap-3">
                        <motion.button
                            onClick={() => setSidebarOpen(!sidebarOpen)}
                            className="p-2 rounded-lg hover:bg-white/5 transition-colors"
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                        >
                            {sidebarOpen ? <X className="w-5 h-5 text-slate-400" /> : <Menu className="w-5 h-5 text-slate-400" />}
                        </motion.button>
                        <div>
                            <h2 className="font-semibold text-white capitalize">{activeTab}</h2>
                            <p className="text-xs text-slate-500">Offline conversational preview</p>
                        </div>
                    </div>

                    {activeTab === 'chat' && (
                        <motion.div
                            className="flex items-center gap-2"
                            initial={{ opacity: 0, x: 20 }}
                            animate={{ opacity: 1, x: 0 }}
                        >
                            <Badge variant="default">
                                Demo only
                            </Badge>
                        </motion.div>
                    )}
                </header>

                <div role="status" className="px-4 py-3 text-sm bg-amber-500/10 text-amber-300 border-b border-amber-500/20">General chatbot UI prototype. No seating allocation in chat, student records, AI provider, RAG, uploads, voice or stored chat history. Use non-sensitive demo messages only. <a className="underline" href="/api/v1/seating/preview">Private synthetic seating reviewer preview</a>.</div>
                {/* Page content */}
                <div className="flex-1 overflow-hidden">
                    <AnimatePresence mode="wait">
                        <motion.div
                            key={activeTab}
                            className="h-full"
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            exit={{ opacity: 0, y: -10 }}
                            transition={{ duration: 0.2 }}
                        >
                            {renderPage()}
                        </motion.div>
                    </AnimatePresence>
                </div>
            </main>

            {/* Toast notifications */}
            <Toaster
                theme="dark"
                position="bottom-right"
                toastOptions={{
                    className: 'glass border-dark-700',
                    style: {
                        background: 'rgba(30, 41, 59, 0.9)',
                        backdropFilter: 'blur(12px)',
                        border: '1px solid rgba(255, 255, 255, 0.1)',
                    },
                }}
            />
        </div>
    );
};

// App with providers
function App() {
    return (
        <ChatProvider>
            <AppContent />
        </ChatProvider>
    );
}

export default App;
