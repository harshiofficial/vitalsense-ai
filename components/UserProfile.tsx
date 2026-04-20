import React, { useState, useEffect } from 'react';
import { User, Save, X } from 'lucide-react';

interface UserProfileProps {
  onProfileUpdate: (profile: UserProfile) => void;
}

export interface UserProfile {
  age: number;
  gender: 'M' | 'F';
  weight: number;
  height: number;
}

export const UserProfile: React.FC<UserProfileProps> = ({ onProfileUpdate }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [profile, setProfile] = useState<UserProfile>({
    age: 25,
    gender: 'M',
    weight: 70,
    height: 170
  });
  
  const [tempProfile, setTempProfile] = useState<UserProfile>(profile);

  // Load profile from localStorage on mount
  useEffect(() => {
    const saved = localStorage.getItem('userProfile');
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        setProfile(parsed);
        setTempProfile(parsed);
        onProfileUpdate(parsed);
      } catch (e) {
        console.error('Failed to load profile:', e);
      }
    }
  }, []);

  const handleSave = () => {
    setProfile(tempProfile);
    localStorage.setItem('userProfile', JSON.stringify(tempProfile));
    onProfileUpdate(tempProfile);
    setIsOpen(false);
  };

  const handleCancel = () => {
    setTempProfile(profile);
    setIsOpen(false);
  };

  const calculateBMI = () => {
    const heightM = tempProfile.height / 100;
    return (tempProfile.weight / (heightM * heightM)).toFixed(1);
  };

  const getBMICategory = () => {
    const bmi = parseFloat(calculateBMI());
    if (bmi < 18.5) return { label: 'Underweight', color: 'text-blue-600' };
    if (bmi < 25) return { label: 'Normal', color: 'text-green-600' };
    if (bmi < 30) return { label: 'Overweight', color: 'text-yellow-600' };
    return { label: 'Obese', color: 'text-red-600' };
  };

  const bmiCategory = getBMICategory();

  return (
    <>
      {/* Profile Button */}
      <button
        onClick={() => setIsOpen(true)}
        className="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
      >
        <User className="w-5 h-5" />
        <div className="text-left">
          <div className="text-sm font-medium">
            {profile.age}y, {profile.gender}, {profile.weight}kg
          </div>
          <div className="text-xs text-gray-400">
            BMI: {calculateBMI()}
          </div>
        </div>
      </button>

      {/* Modal */}
      {isOpen && (
        <div className="fixed inset-0 bg-black bg-opacity-70 flex items-center justify-center z-50 p-4">
          <div className="bg-gray-900 rounded-xl p-6 w-full max-w-md border-2 border-gray-700 shadow-2xl max-h-[90vh] overflow-y-auto">
            {/* Header */}
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-red-500/20 rounded-lg">
                  <User className="w-5 h-5 text-red-400" />
                </div>
                <h2 className="text-xl font-bold text-white">User Profile</h2>
              </div>
              <button
                onClick={handleCancel}
                className="text-gray-400 hover:text-white transition-colors p-2 hover:bg-gray-800 rounded-lg"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Info Message */}
            <div className="mb-4 p-3 bg-blue-500/20 border border-blue-400 rounded-lg">
              <p className="text-xs text-blue-100 leading-relaxed">
                Your characteristics help improve hemoglobin prediction accuracy. All data stays on your device.
              </p>
            </div>

            {/* Form */}
            <div className="space-y-3">
              {/* Age */}
              <div>
                <label className="block text-xs font-semibold mb-1 text-gray-200">
                  Age (years)
                </label>
                <input
                  type="number"
                  min="18"
                  max="100"
                  value={tempProfile.age}
                  onChange={(e) => setTempProfile({ ...tempProfile, age: parseInt(e.target.value) || 25 })}
                  className="w-full px-3 py-2 bg-gray-800 border-2 border-gray-600 rounded-lg focus:outline-none focus:border-red-500 text-white text-sm"
                  placeholder="Enter your age"
                />
              </div>

              {/* Gender */}
              <div>
                <label className="block text-xs font-semibold mb-1 text-gray-200">
                  Gender
                </label>
                <div className="flex gap-2">
                  <button
                    onClick={() => setTempProfile({ ...tempProfile, gender: 'M' })}
                    className={`flex-1 py-2 rounded-lg border-2 transition-colors text-sm font-semibold ${
                      tempProfile.gender === 'M'
                        ? 'bg-red-500 border-red-500 text-white'
                        : 'bg-gray-800 border-gray-600 text-gray-300 hover:border-gray-500'
                    }`}
                  >
                    Male
                  </button>
                  <button
                    onClick={() => setTempProfile({ ...tempProfile, gender: 'F' })}
                    className={`flex-1 py-2 rounded-lg border-2 transition-colors text-sm font-semibold ${
                      tempProfile.gender === 'F'
                        ? 'bg-red-500 border-red-500 text-white'
                        : 'bg-gray-800 border-gray-600 text-gray-300 hover:border-gray-500'
                    }`}
                  >
                    Female
                  </button>
                </div>
              </div>

              {/* Weight */}
              <div>
                <label className="block text-xs font-semibold mb-1 text-gray-200">
                  Weight (kg)
                </label>
                <input
                  type="number"
                  min="30"
                  max="200"
                  value={tempProfile.weight}
                  onChange={(e) => setTempProfile({ ...tempProfile, weight: parseInt(e.target.value) || 70 })}
                  className="w-full px-3 py-2 bg-gray-800 border-2 border-gray-600 rounded-lg focus:outline-none focus:border-red-500 text-white text-sm"
                  placeholder="Enter your weight"
                />
              </div>

              {/* Height */}
              <div>
                <label className="block text-xs font-semibold mb-1 text-gray-200">
                  Height (cm)
                </label>
                <input
                  type="number"
                  min="100"
                  max="250"
                  value={tempProfile.height}
                  onChange={(e) => setTempProfile({ ...tempProfile, height: parseInt(e.target.value) || 170 })}
                  className="w-full px-3 py-2 bg-gray-800 border-2 border-gray-600 rounded-lg focus:outline-none focus:border-red-500 text-white text-sm"
                  placeholder="Enter your height"
                />
              </div>

              {/* BMI Display */}
              <div className="p-3 bg-gray-800 rounded-lg border-2 border-gray-600">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-gray-200">Body Mass Index (BMI)</span>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-white">{calculateBMI()}</div>
                    <div className={`text-xs font-semibold ${bmiCategory.color}`}>
                      {bmiCategory.label}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Actions */}
            <div className="flex gap-3 mt-4">
              <button
                onClick={handleCancel}
                className="flex-1 px-4 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors font-semibold text-white text-sm"
              >
                Cancel
              </button>
              <button
                onClick={handleSave}
                className="flex-1 px-4 py-2 bg-red-500 hover:bg-red-600 rounded-lg transition-colors flex items-center justify-center gap-2 font-semibold text-white text-sm"
              >
                <Save className="w-4 h-4" />
                Save Profile
              </button>
            </div>

            {/* Note */}
            <p className="text-xs text-gray-400 text-center mt-3 leading-relaxed">
              Profile is used to personalize hemoglobin predictions for better accuracy
            </p>
          </div>
        </div>
      )}
    </>
  );
};
