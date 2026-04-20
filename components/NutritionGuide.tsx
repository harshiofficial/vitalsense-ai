
import React, { useState, useMemo } from 'react';
import { 
  Apple, 
  Utensils, 
  Search, 
  Info, 
  ArrowRight, 
  Zap, 
  Beef, 
  Soup, 
  Leaf,
  Send,
  Loader2,
  Sparkles,
  ClipboardCheck,
  ChefHat,
  CheckCircle2,
  XCircle,
  Calendar,
  TrendingUp,
  CircleDashed,
  Settings2,
  Ban,
  HeartHandshake,
  BarChart3,
  Plus,
  X
} from 'lucide-react';
import { 
  CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer, 
  AreaChart, Area
} from 'recharts';
import { GoogleGenAI } from '@google/genai';
import { PatientMetrics, MealLog } from '../types';

interface NutritionGuideProps {
  metrics: PatientMetrics;
}

const defaultDietaryData = [
  {
    type: "Iron Deficiency",
    icon: <Beef className="text-red-500" />,
    foods: ["Red meat", "Spinach", "Lentils", "Fortified cereals"],
    nutrients: ["Heme Iron", "Non-Heme Iron", "Vitamin C"],
    tip: "Avoid coffee or tea with meals as tannins block iron absorption."
  },
  {
    type: "B12 Deficiency",
    icon: <Soup className="text-purple-500" />,
    foods: ["Shellfish", "Eggs", "Dairy", "Nutritional yeast"],
    nutrients: ["Cobalamin", "Folate"],
    tip: "Sublingual supplements may be required if absorption is compromised."
  },
  {
    type: "General Support",
    icon: <Leaf className="text-green-500" />,
    foods: ["Beetroot", "Pomegranate", "Nuts", "Seeds"],
    nutrients: ["Antioxidants", "Chlorophyll"],
    tip: "A varied diet helps maintain a diverse microbiome for better nutrient uptake."
  }
];

const weeklyAdherenceData = [
  { day: 'Mon', adherence: 85 },
  { day: 'Tue', adherence: 60 },
  { day: 'Wed', adherence: 90 },
  { day: 'Thu', adherence: 75 },
  { day: 'Fri', adherence: 40 },
  { day: 'Sat', adherence: 95 },
  { day: 'Sun', adherence: 88 },
];

export const NutritionGuide: React.FC<NutritionGuideProps> = ({ metrics }) => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [personalizing, setPersonalizing] = useState(false);
  const [aiResponse, setAiResponse] = useState<string | null>(null);
  const [personalizedPlan, setPersonalizedPlan] = useState<string | null>(null);
  const [showProfile, setShowProfile] = useState(false);

  // Editable Profile State
  const [allergies, setAllergies] = useState<string[]>(metrics.allergies || []);
  const [preferences, setPreferences] = useState<string[]>(metrics.preferences || []);
  const [newAllergy, setNewAllergy] = useState('');
  const [newPreference, setNewPreference] = useState('');
  
  // Meal Tracking State
  const [mealLogs, setMealLogs] = useState<MealLog[]>([
    { id: '1', name: 'Iron-Rich Spinach Omelette', category: 'Breakfast', status: 'completed', timestamp: Date.now() - 86400000 },
    { id: '2', name: 'Grilled Salmon with Lentils', category: 'Lunch', status: 'completed', timestamp: Date.now() - 43200000 },
    { id: '3', name: 'Beef Stew with Root Vegetables', category: 'Dinner', status: 'skipped', timestamp: Date.now() - 3600000 },
    { id: '4', name: 'Oatmeal with Fortified Milk', category: 'Breakfast', status: 'pending', timestamp: Date.now() },
    { id: '5', name: 'Quinoa & Black Bean Bowl', category: 'Lunch', status: 'pending', timestamp: Date.now() + 1000 },
    { id: '6', name: 'Roasted Turkey & Greens', category: 'Dinner', status: 'pending', timestamp: Date.now() + 2000 },
  ]);

  const adherenceStats = useMemo(() => {
    const finished = mealLogs.filter(m => m.status !== 'pending');
    if (finished.length === 0) return 0;
    const completed = finished.filter(m => m.status === 'completed');
    return Math.round((completed.length / finished.length) * 100);
  }, [mealLogs]);

  const handleUpdateMealStatus = (id: string, status: 'completed' | 'skipped') => {
    setMealLogs(prev => prev.map(m => m.id === id ? { ...m, status } : m));
  };

  const addItem = (list: string[], setList: React.Dispatch<React.SetStateAction<string[]>>, item: string, setItem: React.Dispatch<React.SetStateAction<string>>) => {
    if (item.trim() && !list.includes(item.trim())) {
      setList([...list, item.trim()]);
      setItem('');
    }
  };

  const removeItem = (list: string[], setList: React.Dispatch<React.SetStateAction<string[]>>, itemToRemove: string) => {
    setList(list.filter(i => i !== itemToRemove));
  };

  const handleAskAI = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    try {
      const ai = new GoogleGenAI({ apiKey: process.env.API_KEY });
      const response = await ai.models.generateContent({
        model: 'gemini-3-flash-preview',
        contents: `Act as a clinical nutritionist. A user wants to know about this food in relation to anemia: "${query}". 
        The user has these allergies: ${allergies.join(', ') || 'None'}.
        Explain if it helps with anemia, which nutrients it contains, and any absorption tips. 
        If it's an allergen for them, strictly warn them and suggest an alternative.`
      });
      setAiResponse(response.text);
    } catch (err) {
      setAiResponse("Sorry, I couldn't process that nutrition query. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const generatePersonalizedPlan = async () => {
    setPersonalizing(true);
    try {
      // Check if API key is available
      const apiKey = process.env.API_KEY || process.env.GEMINI_API_KEY;
      
      if (!apiKey) {
        // Provide fallback plan without AI
        const hb = metrics.hemoglobin;
        const gender = metrics.gender;
        const normalThreshold = gender === 'Male' ? 13.0 : 12.0;
        
        let plan = `# Personalized Nutrition Plan\n\n`;
        plan += `## Your Profile\n`;
        plan += `- Hemoglobin: ${hb.toFixed(1)} g/dL\n`;
        plan += `- Status: ${hb < normalThreshold ? 'Below normal' : 'Normal'}\n`;
        plan += `- Gender: ${gender}\n`;
        plan += `- Age: ${metrics.age}\n\n`;
        
        if (allergies.length > 0) {
          plan += `⚠️ **Avoiding:** ${allergies.join(', ')}\n\n`;
        }
        
        if (preferences.length > 0) {
          plan += `✓ **Preferences:** ${preferences.join(', ')}\n\n`;
        }
        
        if (hb < normalThreshold) {
          plan += `## Focus: Iron-Rich Foods\n\n`;
          plan += `Your hemoglobin is below normal. Focus on:\n\n`;
          plan += `### Best Iron Sources:\n`;
          plan += `1. **Red Meat** (beef, lamb) - 2-3 times/week\n`;
          plan += `2. **Poultry** (chicken, turkey) - 3-4 times/week\n`;
          plan += `3. **Fish** (salmon, tuna) - 2-3 times/week\n`;
          plan += `4. **Legumes** (lentils, beans) - daily\n`;
          plan += `5. **Dark Leafy Greens** (spinach, kale) - daily\n`;
          plan += `6. **Fortified Cereals** - breakfast option\n\n`;
          
          plan += `### Sample Day:\n`;
          plan += `**Breakfast:** Fortified cereal with orange juice (Vitamin C helps iron absorption)\n`;
          plan += `**Lunch:** Spinach salad with grilled chicken and lemon dressing\n`;
          plan += `**Snack:** Handful of pumpkin seeds\n`;
          plan += `**Dinner:** Beef stir-fry with broccoli and bell peppers\n\n`;
          
          plan += `### Important Tips:\n`;
          plan += `- Take Vitamin C with iron-rich meals (enhances absorption)\n`;
          plan += `- Avoid tea/coffee with meals (blocks iron absorption)\n`;
          plan += `- Cook in cast iron pans (adds iron to food)\n`;
          plan += `- Space calcium supplements away from iron-rich meals\n\n`;
        } else {
          plan += `## Maintenance Plan\n\n`;
          plan += `Your hemoglobin is normal. Maintain with:\n\n`;
          plan += `- Balanced diet with variety\n`;
          plan += `- Include iron sources 2-3 times/week\n`;
          plan += `- Plenty of fruits and vegetables\n`;
          plan += `- Stay hydrated\n`;
          plan += `- Regular exercise\n\n`;
        }
        
        plan += `## Supplements to Consider:\n`;
        plan += `- Iron supplement (if recommended by doctor)\n`;
        plan += `- Vitamin C (enhances iron absorption)\n`;
        plan += `- B12 (especially if vegetarian)\n`;
        plan += `- Folate (important for red blood cell production)\n\n`;
        
        plan += `⚠️ **Note:** This is general guidance. Consult your doctor for personalized medical advice.\n\n`;
        plan += `💡 **Tip:** To enable AI-powered personalized plans, add a Gemini API key to your .env.local file.`;
        
        setPersonalizedPlan(plan);
      } else {
        // Use AI if API key is available
        const ai = new GoogleGenAI({ apiKey });
        const prompt = `Act as a world-class clinical dietitian specializing in hematology. 
        Analyze these patient metrics: 
        - Hb: ${metrics.hemoglobin} g/dL
        - MCV: ${metrics.mcv} fL
        - Gender: ${metrics.gender}
        - Age: ${metrics.age}
        
        STRICT DIETARY CONSTRAINTS:
        - Allergies (NEVER INCLUDE THESE): ${allergies.join(', ') || 'None'}
        - Preferences (FAVOR THESE): ${preferences.join(', ') || 'None'}

        Generate a HIGHLY GRANULAR nutritional intervention plan. 
        Include:
        1. 'Focus Foods' with exact nutritional reasoning linked to their Hb/MCV markers.
        2. A Detailed 1-day Meal Plan (Breakfast, Lunch, Snack, Dinner) with estimated portion sizes.
        3. Specific ingredient substitutions for their allergies.
        4. A 'Bioavailability Window' tip: when to eat what for maximum absorption.

        Format with bold headings and professional markdown.`;

        const response = await ai.models.generateContent({
          model: 'gemini-3-flash-preview',
          contents: prompt
        });
        setPersonalizedPlan(response.text);
      }
    } catch (err) {
      console.error('Error generating plan:', err);
      setPersonalizedPlan("Failed to generate personalized plan. Error: " + (err as Error).message);
    } finally {
      setPersonalizing(false);
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <header className="flex flex-col lg:flex-row justify-between items-start lg:items-center gap-6">
        <div>
          <h2 className="text-3xl font-black text-gray-900 tracking-tight">NutriPulse AI</h2>
          <p className="text-gray-800 font-medium">Precision dietary management driven by your sensor data</p>
        </div>
        <div className="flex gap-5 w-full lg:w-auto">
          <button 
            onClick={() => setShowProfile(!showProfile)}
            className={`flex-1 lg:flex-none px-6 py-4 rounded-2xl font-bold flex items-center justify-center gap-5 transition-all shadow-sm border ${
              showProfile ? 'bg-slate-900 text-gray-900 border-slate-900' : 'bg-gray-50 text-gray-800 border-gray-300 hover:bg-white'
            }`}
          >
            <Settings2 size={20} />
            {showProfile ? 'Close Profile' : 'Dietary Profile'}
          </button>
          <button 
            onClick={generatePersonalizedPlan}
            disabled={personalizing}
            className="flex-1 lg:flex-none bg-red-600 text-gray-900 px-6 py-4 rounded-2xl font-bold flex items-center justify-center gap-5 hover:bg-red-700 transition-all shadow-lg shadow-red-100 disabled:opacity-50"
          >
            {personalizing ? <Loader2 className="animate-spin" size={20} /> : <Sparkles size={20} />}
            {personalizing ? 'Analyzing...' : 'Generate Plan'}
          </button>
        </div>
      </header>

      {/* Dietary Profile Section (Interactive) */}
      {showProfile && (
        <div className="bg-gray-50 p-8 rounded-[2rem] border-2 border-slate-900/5 shadow-2xl animate-in slide-in-from-top-5 duration-300">
          <div className="flex items-center gap-5 mb-8">
            <div className="bg-slate-900 text-gray-900 p-5 rounded-xl">
              <Settings2 size={24} />
            </div>
            <div>
              <h3 className="text-3xl font-black text-gray-900">Personal Nutrition Profile</h3>
              <p className="text-3xl text-gray-800 font-medium">Customize constraints for AI precision</p>
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-10">
            {/* Allergies Section */}
            <div className="space-y-8">
              <div className="flex items-center gap-5 text-red-700">
                <Ban size={20} />
                <h4 className="font-black uppercase tracking-widest text-3xl">Avoidance & Allergies</h4>
              </div>
              
              <div className="flex flex-wrap gap-5 min-h-[40px] p-5 bg-white rounded-2xl border border-slate-100">
                {allergies.length > 0 ? allergies.map(a => (
                  <span key={a} className="bg-gray-50 text-red-700 px-5 py-1.5 rounded-xl text-3xl font-bold border border-red-100 flex items-center gap-5 shadow-sm animate-in zoom-in-95">
                    {a}
                    <button onClick={() => removeItem(allergies, setAllergies, a)} className="hover:text-red-800 transition-colors">
                      <X size={14} />
                    </button>
                  </span>
                )) : (
                  <p className="text-gray-800 text-3xl italic">No items listed. AI will assume no restrictions.</p>
                )}
              </div>

              <div className="relative">
                <input 
                  type="text" 
                  value={newAllergy}
                  onChange={(e) => setNewAllergy(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && addItem(allergies, setAllergies, newAllergy, setNewAllergy)}
                  placeholder="Add allergy (e.g. Peanuts, Dairy)"
                  className="w-full bg-gray-50 border border-gray-300 rounded-xl px-5 py-4 pr-12 text-3xl focus:ring-2 focus:ring-red-100 focus:border-red-400 outline-none transition-all"
                />
                <button 
                  onClick={() => addItem(allergies, setAllergies, newAllergy, setNewAllergy)}
                  className="absolute right-2 top-5 bg-gray-50 text-gray-900 p-5 rounded-lg hover:bg-red-50 hover:text-red-700 transition-all"
                >
                  <Plus size={18} />
                </button>
              </div>
            </div>

            {/* Preferences Section */}
            <div className="space-y-8">
              <div className="flex items-center gap-5 text-blue-700">
                <HeartHandshake size={20} />
                <h4 className="font-black uppercase tracking-widest text-3xl">Cuisine & Diet Goals</h4>
              </div>
              
              <div className="flex flex-wrap gap-5 min-h-[40px] p-5 bg-white rounded-2xl border border-slate-100">
                {preferences.length > 0 ? preferences.map(p => (
                  <span key={p} className="bg-gray-50 text-blue-700 px-5 py-1.5 rounded-xl text-3xl font-bold border border-blue-100 flex items-center gap-5 shadow-sm animate-in zoom-in-95">
                    {p}
                    <button onClick={() => removeItem(preferences, setPreferences, p)} className="hover:text-blue-800 transition-colors">
                      <X size={14} />
                    </button>
                  </span>
                )) : (
                  <p className="text-gray-800 text-3xl italic">No preferences set. AI will use generic defaults.</p>
                )}
              </div>

              <div className="relative">
                <input 
                  type="text" 
                  value={newPreference}
                  onChange={(e) => setNewPreference(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && addItem(preferences, setPreferences, newPreference, setNewPreference)}
                  placeholder="Add preference (e.g. Vegan, Keto, Italian)"
                  className="w-full bg-gray-50 border border-gray-300 rounded-xl px-5 py-4 pr-12 text-3xl focus:ring-2 focus:ring-blue-100 focus:border-blue-400 outline-none transition-all"
                />
                <button 
                  onClick={() => addItem(preferences, setPreferences, newPreference, setNewPreference)}
                  className="absolute right-2 top-5 bg-gray-50 text-gray-900 p-5 rounded-lg hover:bg-blue-50 hover:text-blue-700 transition-all"
                >
                  <Plus size={18} />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Progress & Meal Tracker Section */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        <div className="lg:col-span-8 space-y-8">
          {/* Adherence Overview & Trend Chart */}
          <div className="bg-gray-50 p-8 rounded-[2rem] border border-slate-100 shadow-sm overflow-hidden relative group">
            <div className="flex flex-col xl:flex-row items-center gap-10 relative z-10">
              {/* Circular Adherence Metric */}
              <div className="flex flex-col items-center gap-5 shrink-0">
                <div className="relative w-36 h-36 flex items-center justify-center">
                  <svg className="w-full h-full transform -rotate-90">
                    <circle cx="72" cy="72" r="66" stroke="currentColor" strokeWidth="10" fill="transparent" className="text-slate-100" />
                    <circle 
                      cx="72" cy="72" r="66" stroke="currentColor" strokeWidth="10" fill="transparent" 
                      strokeDasharray={414.7}
                      strokeDashoffset={414.7 - (414.7 * adherenceStats) / 100}
                      className="text-red-700 transition-all duration-1000 ease-out" 
                      strokeLinecap="round"
                    />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-3xl font-black text-gray-900">{adherenceStats}%</span>
                    <span className="text-[10px] font-bold text-gray-800 uppercase tracking-widest">Today</span>
                  </div>
                </div>
                <div className="text-center">
                    <h3 className="text-3xl font-black text-gray-900 leading-tight">Current Adherence</h3>
                    <p className="text-[10px] font-bold text-gray-800 uppercase tracking-widest mt-1">Daily Target Met</p>
                </div>
              </div>

              {/* Weekly Trend Chart */}
              <div className="flex-1 w-full h-48 md:h-56">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-5">
                    <BarChart3 size={18} className="text-red-500" />
                    <h4 className="text-3xl font-black text-gray-900 uppercase tracking-widest">Weekly Progress Trend</h4>
                  </div>
                  <span className="text-[10px] font-bold text-gray-800">PAST 7 DAYS</span>
                </div>
                <ResponsiveContainer width="100%" height="80%">
                  <AreaChart data={weeklyAdherenceData}>
                    <defs>
                      <linearGradient id="colorAdherence" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#ef4444" stopOpacity={0.15}/>
                        <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis 
                      dataKey="day" 
                      axisLine={false} 
                      tickLine={false} 
                      tick={{fill: '#94a3b8', fontSize: 10, fontWeight: 700}} 
                    />
                    <YAxis hide domain={[0, 100]} />
                    <Tooltip 
                      contentStyle={{borderRadius: '16px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)', fontSize: '12px'}}
                      formatter={(value: number) => [`${value}%`, 'Adherence']}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="adherence" 
                      stroke="#ef4444" 
                      strokeWidth={3} 
                      fillOpacity={1} 
                      fill="url(#colorAdherence)" 
                      animationDuration={1500}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Today's Meals */}
          <div className="bg-gray-50 p-8 rounded-[2rem] border border-slate-100 shadow-sm">
            <div className="flex items-center justify-between mb-8">
               <div className="flex items-center gap-5">
                  <div className="bg-blue-50 p-5.5 rounded-2xl text-blue-700">
                    <Calendar size={24} />
                  </div>
                  <h3 className="text-3xl font-black text-gray-900">Today's Meal Log</h3>
               </div>
               <span className="text-[10px] font-bold text-gray-800 uppercase tracking-widest bg-white px-5 py-1.5 rounded-lg border border-slate-100 cursor-default">Plan Auto-Synced</span>
            </div>

            <div className="space-y-8">
              {mealLogs.filter(m => new Date(m.timestamp).toDateString() === new Date().toDateString()).map((meal) => (
                <div key={meal.id} className="group flex items-center justify-between p-5 bg-white/50 hover:bg-gray-50 rounded-2xl border border-transparent hover:border-slate-100 hover:shadow-md transition-all">
                  <div className="flex items-center gap-5">
                    <div className={`p-5 rounded-xl ${
                      meal.category === 'Breakfast' ? 'bg-amber-50 text-amber-600' :
                      meal.category === 'Lunch' ? 'bg-blue-50 text-blue-700' : 'bg-indigo-50 text-indigo-600'
                    }`}>
                      <Utensils size={20} />
                    </div>
                    <div>
                      <p className="text-[10px] font-bold text-gray-800 uppercase tracking-widest">{meal.category}</p>
                      <h4 className="font-bold text-gray-900 group-hover:text-blue-700 transition-colors">{meal.name}</h4>
                    </div>
                  </div>
                  
                  <div className="flex items-center gap-5">
                    {meal.status === 'pending' ? (
                      <>
                        <button 
                          onClick={() => handleUpdateMealStatus(meal.id, 'skipped')}
                          className="p-5 text-slate-300 hover:text-red-500 transition-colors"
                          title="Mark as Skipped"
                        >
                          <XCircle size={24} />
                        </button>
                        <button 
                          onClick={() => handleUpdateMealStatus(meal.id, 'completed')}
                          className="p-5 text-slate-300 hover:text-green-500 transition-colors"
                          title="Mark as Completed"
                        >
                          <CheckCircle2 size={24} />
                        </button>
                      </>
                    ) : (
                      <div className={`flex items-center gap-5 px-5 py-1 rounded-full text-[10px] font-black uppercase tracking-widest ${
                        meal.status === 'completed' ? 'bg-green-100 text-green-200' : 'bg-red-100 text-red-200'
                      }`}>
                        {meal.status === 'completed' ? <CheckCircle2 size={12} /> : <XCircle size={12} />}
                        {meal.status}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Sidebar Info */}
        <div className="lg:col-span-4 space-y-8">
           <div className="bg-slate-900 text-gray-900 p-8 rounded-[2rem] shadow-xl overflow-hidden relative">
              <div className="relative z-10">
                <h3 className="text-3xl font-black mb-4 flex items-center gap-5">
                  <TrendingUp size={20} className="text-green-700" />
                  Impact Analysis
                </h3>
                <p className="text-3xl text-gray-800 font-medium mb-6">Following your plan consistently is estimated to improve Hb by +0.2 g/dL per week.</p>
                <div className="space-y-8">
                  <div className="bg-gray-50/5 p-5 rounded-2xl border border-white/10">
                    <p className="text-[10px] font-bold text-gray-800 uppercase tracking-widest mb-1">Weekly Streak</p>
                    <p className="text-3xl font-black">4 Days</p>
                  </div>
                  <div className="bg-gray-50/5 p-5 rounded-2xl border border-white/10">
                    <p className="text-[10px] font-bold text-gray-800 uppercase tracking-widest mb-1">Last Logged</p>
                    <p className="text-3xl font-bold text-slate-300">Lunch, Today</p>
                  </div>
                </div>
              </div>
              <div className="absolute -bottom-12 -right-12 opacity-5">
                <CircleDashed size={200} />
              </div>
           </div>

           <div className="bg-gray-50 p-8 rounded-[2rem] border border-slate-100 shadow-sm">
             <h4 className="text-3xl font-black text-gray-900 uppercase tracking-wider mb-6">Recent History</h4>
             <div className="space-y-8">
               {mealLogs.filter(m => m.status !== 'pending').slice(0, 3).map(log => (
                 <div key={log.id} className="flex items-center justify-between">
                   <div className="flex flex-col">
                     <span className="text-3xl font-bold text-gray-800 truncate max-w-[120px]">{log.name}</span>
                     <span className="text-[10px] text-gray-800">{new Date(log.timestamp).toLocaleDateString()}</span>
                   </div>
                   <span className={`text-[8px] font-black uppercase px-2 py-0.5 rounded ${log.status === 'completed' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                     {log.status}
                   </span>
                 </div>
               ))}
             </div>
             <button className="w-full mt-6 text-3xl font-bold text-gray-800 hover:text-gray-900 transition-colors uppercase tracking-widest text-center">View All Logs</button>
           </div>
        </div>
      </div>

      {/* AI Plans & Interaction Section */}
      <div className="space-y-8">
        {personalizedPlan && (
          <div className="bg-gray-50 p-8 rounded-[2rem] border-2 border-red-50 shadow-xl shadow-red-50/50 animate-in slide-in-from-bottom-4 duration-500">
            <div className="flex items-center justify-between mb-8">
              <div className="flex items-center gap-5">
                <div className="bg-red-50 p-5 rounded-2xl text-red-700">
                  <ClipboardCheck size={28} />
                </div>
                <div>
                  <h3 className="text-3xl font-black text-gray-900">Personalized AI Intervention Plan</h3>
                  <p className="text-gray-800 text-3xl font-semibold">Respecting {allergies.length} restrictions & {preferences.length} flavor preferences</p>
                </div>
              </div>
              <button 
                onClick={() => {
                  const blob = new Blob([personalizedPlan], { type: 'text/markdown' });
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement('a');
                  a.href = url;
                  a.download = `nutrition-plan-${new Date().toISOString().split('T')[0]}.md`;
                  a.click();
                }}
                className="text-3xl font-bold text-gray-800 hover:text-gray-900 px-5 py-4 border border-gray-300 rounded-xl hover:bg-white transition-all flex items-center gap-5"
              >
                <Download size={16} />
                Export Plan
              </button>
            </div>
            
            {/* Formatted Content */}
            <div className="space-y-8">
              {personalizedPlan.split('\n\n').map((section, idx) => {
                // Check if it's a heading
                if (section.startsWith('# ')) {
                  return (
                    <h2 key={idx} className="text-3xl font-bold text-gray-900 mt-8 mb-4 pb-3 border-b-2 border-red-100">
                      {section.replace('# ', '')}
                    </h2>
                  );
                } else if (section.startsWith('## ')) {
                  return (
                    <h3 key={idx} className="text-3xl font-bold text-gray-900 mt-6 mb-3 flex items-center gap-5">
                      <span className="w-1.5 h-6 bg-red-500 rounded-full"></span>
                      {section.replace('## ', '')}
                    </h3>
                  );
                } else if (section.startsWith('### ')) {
                  return (
                    <h4 key={idx} className="text-3xl font-semibold text-gray-800 mt-4 mb-2">
                      {section.replace('### ', '')}
                    </h4>
                  );
                } else if (section.startsWith('- ') || section.startsWith('* ')) {
                  // List items
                  const items = section.split('\n').filter(line => line.trim());
                  return (
                    <ul key={idx} className="space-y-2 ml-4">
                      {items.map((item, i) => (
                        <li key={i} className="flex items-start gap-5 text-gray-800">
                          <span className="text-red-500 mt-1.5">●</span>
                          <span className="flex-1">{item.replace(/^[-*]\s/, '')}</span>
                        </li>
                      ))}
                    </ul>
                  );
                } else if (section.match(/^\d+\./)) {
                  // Numbered list
                  const items = section.split('\n').filter(line => line.trim());
                  return (
                    <ol key={idx} className="space-y-2 ml-4">
                      {items.map((item, i) => (
                        <li key={i} className="flex items-start gap-5 text-gray-800">
                          <span className="font-bold text-red-500 min-w-[24px]">{i + 1}.</span>
                          <span className="flex-1">{item.replace(/^\d+\.\s/, '')}</span>
                        </li>
                      ))}
                    </ol>
                  );
                } else if (section.startsWith('⚠️') || section.startsWith('💡') || section.startsWith('✓')) {
                  // Special callouts
                  const icon = section.charAt(0);
                  const content = section.substring(2);
                  const bgColor = icon === '⚠️' ? 'bg-yellow-50 border-yellow-300' : 
                                 icon === '💡' ? 'bg-blue-50 border-blue-300' : 
                                 'bg-green-50 border-green-300';
                  return (
                    <div key={idx} className={`p-5 rounded-xl border-2 ${bgColor}`}>
                      <p className="text-3xl font-medium text-gray-800 leading-relaxed">
                        <span className="text-3xl mr-2">{icon}</span>
                        {content}
                      </p>
                    </div>
                  );
                } else if (section.startsWith('**') || section.includes('**')) {
                  // Bold text
                  const parts = section.split('**');
                  return (
                    <p key={idx} className="text-gray-800 leading-relaxed">
                      {parts.map((part, i) => 
                        i % 2 === 1 ? <strong key={i} className="font-bold text-gray-900">{part}</strong> : part
                      )}
                    </p>
                  );
                } else if (section.trim()) {
                  // Regular paragraph
                  return (
                    <p key={idx} className="text-gray-800 leading-relaxed">
                      {section}
                    </p>
                  );
                }
                return null;
              })}
            </div>

            <div className="mt-8 flex flex-col md:flex-row gap-5 items-center justify-between border-t border-slate-100 pt-8">
               <div className="flex items-center gap-5">
                  <ChefHat className="text-red-500" size={20} />
                  <p className="text-3xl font-bold text-gray-800 uppercase tracking-widest">Hematology Protocol v3.8 (User-Aware Mode)</p>
               </div>
               <div className="flex gap-5">
                 <button 
                   onClick={() => window.print()}
                   className="text-3xl font-black text-gray-800 hover:text-gray-900 px-6 py-4 border border-gray-300 rounded-xl hover:bg-white transition-all"
                 >
                   Print Guide
                 </button>
                 <button className="text-3xl font-black text-red-700 bg-red-50 hover:bg-red-100 px-6 py-4 rounded-2xl transition-all shadow-sm shadow-red-100">
                   Apply to Tracker
                 </button>
               </div>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <div className="bg-gray-50 p-10 rounded-3xl border border-slate-100 shadow-sm relative overflow-hidden">
              <div className="relative z-10">
                <div className="flex items-center gap-5 mb-8">
                  <div className="p-5 bg-amber-50 rounded-xl text-amber-500">
                    <Zap size={24} />
                  </div>
                  <h3 className="text-3xl font-black text-gray-900 tracking-tight text-shadow">AI Ingredient Analysis</h3>
                </div>
                
                <form onSubmit={handleAskAI} className="relative mb-8">
                  <input 
                    type="text" 
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="E.g., 'Is dark chocolate good for iron?'"
                    className="w-full bg-white border border-gray-300 rounded-2xl px-6 py-5 pr-16 text-gray-800 font-medium focus:ring-4 focus:ring-blue-50 focus:border-blue-400 outline-none transition-all shadow-inner"
                  />
                  <button 
                    type="submit"
                    disabled={loading}
                    className="absolute right-4 top-5 bg-blue-600 text-gray-900 p-5 rounded-xl hover:bg-blue-700 transition-all disabled:opacity-50 shadow-lg shadow-blue-100"
                  >
                    {loading ? <Loader2 className="animate-spin" size={24} /> : <Send size={24} />}
                  </button>
                </form>
                
                {aiResponse && (
                  <div className="bg-gray-50 p-8 rounded-2xl border border-slate-100 shadow-sm animate-in fade-in zoom-in-95 duration-300">
                    <p className="text-3xl text-gray-800 leading-relaxed whitespace-pre-wrap font-medium">{aiResponse}</p>
                  </div>
                )}
              </div>
              <div className="absolute top-0 right-0 p-8 opacity-5 pointer-events-none">
                <Search size={120} />
              </div>
            </div>
          </div>

          <div className="space-y-8">
            <div className="bg-slate-900 text-gray-900 p-8 rounded-[2rem] shadow-2xl relative overflow-hidden group">
               <div className="relative z-10">
                 <h3 className="text-3xl font-black mb-4 tracking-tight">Standard Protocols</h3>
                 <div className="space-y-8">
                    {defaultDietaryData.slice(0, 2).map((diet, i) => (
                      <div key={i} className="flex items-center gap-5 p-5 bg-gray-50/5 rounded-2xl border border-white/10">
                        <div className="p-5 bg-gray-50/10 rounded-xl">{diet.icon}</div>
                        <div>
                          <p className="text-3xl font-bold text-gray-900">{diet.type}</p>
                          <p className="text-[10px] text-gray-800">{diet.nutrients.join(', ')}</p>
                        </div>
                      </div>
                    ))}
                 </div>
               </div>
               <div className="absolute -bottom-10 -right-10 opacity-5 group-hover:scale-110 transition-transform duration-700">
                <Utensils size={200} />
              </div>
            </div>

            <div className="bg-gray-50 p-8 rounded-[2rem] border border-slate-100 shadow-sm">
              <div className="flex items-center gap-5 mb-4">
                <Info size={18} className="text-blue-500" />
                <h4 className="text-3xl font-black text-gray-900 uppercase tracking-widest">Nutrition Tip</h4>
              </div>
              <p className="text-3xl text-gray-800 leading-relaxed font-medium">
                Combine non-heme iron sources (like spinach or lentils) with Vitamin C rich foods (like bell peppers or oranges) to triple absorption efficiency.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
