import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { X, Save, MessageSquare, Tag, Paperclip, FileText, Send, Plus } from 'lucide-react';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

export default function AnnotationsPanel({ datasetName, columnName, onClose, showNotification }) {
  const [activeTab, setActiveTab] = useState('description');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  // State
  const [description, setDescription] = useState('');
  const [businessMeaning, setBusinessMeaning] = useState('');
  const [comments, setComments] = useState([]);
  const [tags, setTags] = useState([]);
  const [notes, setNotes] = useState([]);

  // New item inputs
  const [newComment, setNewComment] = useState('');
  const [commentUser, setCommentUser] = useState('Admin User');
  const [newTag, setNewTag] = useState('');
  const [newTagColor, setNewTagColor] = useState('#7c4dff');
  const [newNote, setNewNote] = useState('');

  useEffect(() => {
    if (datasetName && columnName) {
      setLoading(true);
      axios.get(`${API_URL}/annotations/${encodeURIComponent(datasetName)}/${encodeURIComponent(columnName)}`)
        .then(res => {
          const data = res.data;
          setDescription(data.description || '');
          setBusinessMeaning(data.business_meaning || '');
          setComments(data.comments || []);
          setTags(data.tags || []);
          setNotes(data.notes || []);
        })
        .catch(err => {
          console.error("Failed to load annotations:", err);
        })
        .finally(() => setLoading(false));
    }
  }, [datasetName, columnName]);

  const handleSave = async (updatedData = null) => {
    setSaving(true);
    const dataToSave = updatedData || {
      description,
      business_meaning: businessMeaning,
      tags,
      comments,
      notes
    };
    try {
      await axios.post(`${API_URL}/annotations/${encodeURIComponent(datasetName)}/${encodeURIComponent(columnName)}`, dataToSave);
      if (showNotification) showNotification("Annotations saved!");
    } catch (e) {
      console.error(e);
      if (showNotification) showNotification("Failed to save annotations.");
    } finally {
      setSaving(false);
    }
  };

  const handleAddComment = () => {
    if (!newComment.trim()) return;
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const updated = [...comments, { user: commentUser, text: newComment, time }];
    setComments(updated);
    setNewComment('');
    handleSave({ description, business_meaning: businessMeaning, tags, comments: updated, notes });
  };

  const handleAddTag = () => {
    if (!newTag.trim()) return;
    const updated = [...tags, { name: newTag, color: newTagColor }];
    setTags(updated);
    setNewTag('');
    handleSave({ description, business_meaning: businessMeaning, tags: updated, comments, notes });
  };

  const handleAddNote = () => {
    if (!newNote.trim()) return;
    const time = new Date().toLocaleString();
    const updated = [...notes, { text: newNote, time }];
    setNotes(updated);
    setNewNote('');
    handleSave({ description, business_meaning: businessMeaning, tags, comments, notes: updated });
  };

  if (!datasetName || !columnName) return null;

  return (
    <div className="fixed inset-y-0 right-0 w-96 bg-slate-900 border-l border-white/10 shadow-2xl z-[100] flex flex-col transform transition-transform animate-slide-in-right">
      <div className="p-4 border-b border-white/10 bg-gradient-to-br from-indigo-900 to-purple-900 flex justify-between items-center text-white">
        <div>
          <h3 className="font-bold">Annotate Column</h3>
          <p className="text-xs text-indigo-200">{columnName} • {datasetName}</p>
        </div>
        <button onClick={onClose} className="p-1.5 bg-white/10 hover:bg-red-500/80 rounded-lg transition-colors">
          <X size={16} />
        </button>
      </div>

      <div className="flex border-b border-white/10 bg-slate-900/50">
        <button onClick={() => setActiveTab('description')} className={`flex-1 p-3 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors ${activeTab === 'description' ? 'text-indigo-400 border-b-2 border-indigo-400' : 'text-gray-400 hover:text-white'}`}><FileText size={14}/> Details</button>
        <button onClick={() => setActiveTab('comments')} className={`flex-1 p-3 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors ${activeTab === 'comments' ? 'text-indigo-400 border-b-2 border-indigo-400' : 'text-gray-400 hover:text-white'}`}><MessageSquare size={14}/> Comments</button>
        <button onClick={() => setActiveTab('tags')} className={`flex-1 p-3 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors ${activeTab === 'tags' ? 'text-indigo-400 border-b-2 border-indigo-400' : 'text-gray-400 hover:text-white'}`}><Tag size={14}/> Tags</button>
        <button onClick={() => setActiveTab('notes')} className={`flex-1 p-3 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors ${activeTab === 'notes' ? 'text-indigo-400 border-b-2 border-indigo-400' : 'text-gray-400 hover:text-white'}`}><Paperclip size={14}/> Notes</button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 custom-scrollbar bg-slate-950 text-gray-200">
        {loading ? (
          <div className="flex justify-center items-center h-32"><div className="spinner-gradient"></div></div>
        ) : (
          <>
            {activeTab === 'description' && (
              <div className="space-y-4 animate-fade-in">
                <div>
                  <label className="block text-xs text-gray-400 mb-1">Column Description</label>
                  <textarea 
                    value={description}
                    onChange={e => setDescription(e.target.value)}
                    className="w-full bg-slate-900 border border-white/10 rounded-lg p-2.5 text-sm focus:border-indigo-500 focus:outline-none min-h-[100px]"
                    placeholder="Describe what this column represents..."
                  />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1">Business Meaning</label>
                  <textarea 
                    value={businessMeaning}
                    onChange={e => setBusinessMeaning(e.target.value)}
                    className="w-full bg-slate-900 border border-white/10 rounded-lg p-2.5 text-sm focus:border-indigo-500 focus:outline-none min-h-[100px]"
                    placeholder="How is this column used in a business context?"
                  />
                </div>
                <button 
                  onClick={() => handleSave()} 
                  disabled={saving}
                  className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-semibold flex items-center justify-center gap-2 transition-colors disabled:opacity-50"
                >
                  <Save size={16} /> {saving ? "Saving..." : "Save Details"}
                </button>
              </div>
            )}

            {activeTab === 'comments' && (
              <div className="space-y-4 animate-fade-in flex flex-col h-full">
                <div className="flex-1 overflow-y-auto space-y-3">
                  {comments.length === 0 ? (
                    <div className="text-center text-gray-500 text-sm mt-8">No comments yet.</div>
                  ) : (
                    comments.map((c, i) => (
                      <div key={i} className="bg-slate-900 border border-white/10 rounded-lg p-3">
                        <div className="flex justify-between items-center mb-1">
                          <span className="font-semibold text-sm text-indigo-300">{c.user}</span>
                          <span className="text-xs text-gray-500">{c.time}</span>
                        </div>
                        <p className="text-sm">{c.text}</p>
                      </div>
                    ))
                  )}
                </div>
                <div className="mt-4 border-t border-white/10 pt-4 space-y-2">
                  <input 
                    type="text" 
                    value={commentUser} 
                    onChange={e => setCommentUser(e.target.value)}
                    className="w-full bg-slate-900 border border-white/10 rounded-lg p-2 text-xs focus:border-indigo-500 focus:outline-none"
                    placeholder="Your Name"
                  />
                  <div className="flex gap-2">
                    <input 
                      type="text" 
                      value={newComment} 
                      onChange={e => setNewComment(e.target.value)}
                      onKeyDown={e => e.key === 'Enter' && handleAddComment()}
                      className="flex-1 bg-slate-900 border border-white/10 rounded-lg p-2 text-sm focus:border-indigo-500 focus:outline-none"
                      placeholder="Type a comment..."
                    />
                    <button onClick={handleAddComment} className="p-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors"><Send size={16}/></button>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'tags' && (
              <div className="space-y-4 animate-fade-in">
                <div className="flex flex-wrap gap-2 mb-6">
                  {tags.length === 0 ? (
                    <div className="text-gray-500 text-sm w-full text-center">No tags added.</div>
                  ) : (
                    tags.map((t, i) => (
                      <span key={i} style={{backgroundColor: t.color}} className="px-3 py-1 rounded-full text-xs font-semibold text-white shadow-sm flex items-center gap-1">
                        <Tag size={12}/> {t.name}
                      </span>
                    ))
                  )}
                </div>
                <div className="border-t border-white/10 pt-4 space-y-3">
                  <h4 className="text-sm font-semibold">Add New Tag</h4>
                  <div className="flex gap-2 items-center">
                    <input type="color" value={newTagColor} onChange={e => setNewTagColor(e.target.value)} className="w-8 h-8 rounded cursor-pointer bg-transparent border-0 p-0" />
                    <input 
                      type="text" 
                      value={newTag} 
                      onChange={e => setNewTag(e.target.value)}
                      onKeyDown={e => e.key === 'Enter' && handleAddTag()}
                      className="flex-1 bg-slate-900 border border-white/10 rounded-lg p-2 text-sm focus:border-indigo-500 focus:outline-none"
                      placeholder="e.g. PII, Sensitive..."
                    />
                    <button onClick={handleAddTag} className="p-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors"><Plus size={16}/></button>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'notes' && (
              <div className="space-y-4 animate-fade-in flex flex-col h-full">
                <div className="flex-1 overflow-y-auto space-y-3">
                  {notes.length === 0 ? (
                    <div className="text-center text-gray-500 text-sm mt-8">No notes yet.</div>
                  ) : (
                    notes.map((n, i) => (
                      <div key={i} className="bg-slate-900 border-l-4 border-purple-500 rounded-r-lg p-3 shadow-md">
                        <div className="text-xs text-gray-500 mb-1">{n.time}</div>
                        <p className="text-sm">{n.text}</p>
                      </div>
                    ))
                  )}
                </div>
                <div className="mt-4 border-t border-white/10 pt-4 flex gap-2">
                  <textarea 
                    value={newNote} 
                    onChange={e => setNewNote(e.target.value)}
                    className="flex-1 bg-slate-900 border border-white/10 rounded-lg p-2.5 text-sm focus:border-indigo-500 focus:outline-none min-h-[60px]"
                    placeholder="Add a note..."
                  />
                  <button onClick={handleAddNote} className="px-3 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors flex items-center justify-center"><Save size={16}/></button>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      <style dangerouslySetInnerHTML={{__html: `
        @keyframes slideInRight {
          from { transform: translateX(100%); }
          to { transform: translateX(0); }
        }
        .animate-slide-in-right {
          animation: slideInRight 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }
        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }
        .animate-fade-in {
          animation: fadeIn 0.2s ease-in-out forwards;
        }
      `}} />
    </div>
  );
}
