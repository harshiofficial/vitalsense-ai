import React, { useState } from 'react';
import { 
  Search, 
  ExternalLink, 
  Loader2, 
  Sparkles,
  BookOpen,
  ArrowRight,
  Shield
} from 'lucide-react';
import { GoogleGenAI } from '@google/genai';

export const ResearchHub: React.FC = () => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [researchData, setResearchData] = useState<{
    text: string;
    links: any[];
  } | null>(null);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const apiKey = import.meta.env.VITE_GEMINI_API_KEY || 'AIzaSyCpjVLwjHLto3UJSrImIH13795EJmpUIuc';
      const ai = new GoogleGenAI({ apiKey });
      const response = await ai.models.generateContent({
        model: "gemini-3-flash-preview",
        contents: query,
        config: {
          tools: [{googleSearch: {}}],
        },
      });

      const text = response.text || "No insights found for this query.";
      const links = response.candidates?.[0]?.groundingMetadata?.groundingChunks || [];
      
      setResearchData({ text, links });
    } catch (err) {
      console.error("Search failed", err);
      setResearchData({
        text: "Search functionality requires API configuration. Please check your settings.",
        links: []
      });
    } finally {
      setLoading(false);
    }
  };

  const quickSearches = [
    "Latest B12 deficiency treatments 2024",
    "Hematology clinics near me",
    "Natural ways to increase iron absorption",
    "Clinical trials for sickle cell anemia"
  ];

  return (
    <div className="p-6 space-y-8">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold text-gray-900">HemaSearch Research Hub</h2>
        <p className="text-3xl text-gray-800">Grounded medical intelligence powered by Google Search</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Search Section */}
        <div className="lg:col-span-2 space-y-8">
          <div className="bg-gray-50 border border-gray-300 rounded-xl p-6">
            <form onSubmit={handleSearch} className="relative mb-6">
              <input 
                type="text" 
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Ask about medical research, clinics, or symptoms..."
                className="w-full bg-white border border-gray-300 rounded-lg px-5 py-4 pr-14 text-3xl focus:ring-2 focus:ring-red-100 focus:border-red-400 outline-none transition-all"
              />
              <button 
                type="submit"
                disabled={loading}
                className="absolute right-3 top-5 bg-red-600 text-gray-900 p-5.5 rounded-lg hover:bg-red-700 transition-all disabled:opacity-50"
              >
                {loading ? <Loader2 className="animate-spin" size={20} /> : <Search size={20} />}
              </button>
            </form>

            {researchData && (
              <div className="space-y-8">
                {/* AI Synthesis */}
                <div className="bg-red-50 border border-red-100 rounded-xl p-6">
                  <div className="flex items-center gap-5 mb-3 text-red-700">
                    <Sparkles size={18} />
                    <h3 className="font-semibold uppercase tracking-wide text-3xl">AI Synthesis</h3>
                  </div>
                  <p className="text-3xl text-gray-800 leading-relaxed">{researchData.text}</p>
                </div>

                {/* Sources */}
                {researchData.links.length > 0 && (
                  <div>
                    <h4 className="text-3xl font-bold text-gray-900 uppercase tracking-wide mb-4">Verified Sources</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                      {researchData.links.map((link, idx) => (
                        <a 
                          key={idx} 
                          href={link.web?.uri} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="bg-gray-50 border border-gray-300 p-5 rounded-lg hover:border-red-300 hover:shadow-md transition-all flex items-center justify-between group"
                        >
                          <div className="overflow-hidden">
                            <span className="text-3xl font-semibold text-gray-900 truncate block">{link.web?.title || "Research Source"}</span>
                            <span className="text-[10px] text-gray-800 truncate block">{link.web?.uri}</span>
                          </div>
                          <ExternalLink size={14} className="text-slate-300 group-hover:text-red-500 transition-colors shrink-0 ml-2" />
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-8">
          {/* Quick Explore */}
          <div className="bg-slate-900 text-gray-900 rounded-xl p-6">
            <h3 className="text-3xl font-bold mb-4 flex items-center gap-5">
              <BookOpen size={18} className="text-red-700" />
              Quick Explore
            </h3>
            <div className="space-y-2">
              {quickSearches.map((s, idx) => (
                <button 
                  key={idx} 
                  onClick={() => setQuery(s)}
                  className="w-full text-left p-5 bg-gray-50/5 border border-white/10 rounded-lg text-3xl font-semibold hover:bg-gray-50/10 hover:border-white/20 transition-all flex items-center justify-between group"
                >
                  <span className="opacity-70 group-hover:opacity-100">{s}</span>
                  <ArrowRight size={12} className="opacity-30 group-hover:opacity-100" />
                </button>
              ))}
            </div>
          </div>

          {/* Research Ethics */}
          <div className="bg-gray-50 border border-gray-300 rounded-xl p-6">
            <div className="flex items-center gap-5 mb-3 text-blue-700">
              <Shield size={20} />
              <h4 className="text-3xl font-bold text-gray-900 uppercase tracking-wide">Research Ethics</h4>
            </div>
            <p className="text-3xl text-gray-800 leading-relaxed">
              All information provided is synthesized from publicly available medical databases. Always consult a hematologist before making medical decisions.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
