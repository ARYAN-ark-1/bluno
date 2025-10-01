import React, { useState, useEffect } from "react";
import { BrowserRouter, Routes, Route, Link, useNavigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Textarea } from "./components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./components/ui/select";
import { Card, CardContent, CardHeader, CardTitle } from "./components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "./components/ui/dialog";
import { Badge } from "./components/ui/badge";
import { toast } from "sonner";
import { Toaster } from "./components/ui/sonner";
import { Plus, Edit, Trash2, ExternalLink, Eye, Settings } from "lucide-react";
import "@/App.css";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Main Stories Display Component (User View)
const StoriesDisplay = ({ stories, onViewAdmin }) => {
  const navigate = useNavigate();

  const handleCTAClick = (story) => {
    if (story.cta_type === 'external') {
      window.open(story.cta_url, '_blank', 'noopener,noreferrer');
    } else {
      navigate(story.cta_url);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md border-b border-blue-100 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-xl flex items-center justify-center">
                <span className="text-white font-bold text-lg">W</span>
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">WebPe Stories</h1>
                <p className="text-sm text-gray-600">Discover new features and updates</p>
              </div>
            </div>
            <Button 
              onClick={onViewAdmin}
              variant="outline" 
              className="flex items-center gap-2 hover:bg-blue-50"
              data-testid="admin-panel-btn"
            >
              <Settings className="w-4 h-4" />
              Admin Panel
            </Button>
          </div>
        </div>
      </header>

      {/* Stories Grid */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {stories.length === 0 ? (
          <div className="text-center py-16" data-testid="no-stories-message">
            <div className="w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-6">
              <Eye className="w-12 h-12 text-blue-600" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">No Stories Yet</h3>
            <p className="text-gray-600 mb-6">Create your first story to get started!</p>
            <Button onClick={onViewAdmin} className="bg-blue-600 hover:bg-blue-700" data-testid="create-first-story-btn">
              <Plus className="w-4 h-4 mr-2" />
              Create Story
            </Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {stories.map((story, index) => (
              <Card 
                key={story.id} 
                className="group hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1 bg-white/70 backdrop-blur-sm border-0 shadow-lg"
                data-testid={`story-card-${index}`}
              >
                {story.image_url && (
                  <div className="relative overflow-hidden rounded-t-lg">
                    <img 
                      src={story.image_url} 
                      alt={story.title}
                      className="w-full h-48 object-cover group-hover:scale-105 transition-transform duration-300"
                      data-testid={`story-image-${index}`}
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
                  </div>
                )}
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="text-xl font-semibold text-gray-900 group-hover:text-blue-600 transition-colors" data-testid={`story-title-${index}`}>
                      {story.title}
                    </h3>
                    <Badge 
                      variant={story.cta_type === 'external' ? 'secondary' : 'default'} 
                      className="ml-2 flex-shrink-0"
                      data-testid={`story-cta-type-${index}`}
                    >
                      {story.cta_type === 'external' ? <ExternalLink className="w-3 h-3" /> : '↗'}
                    </Badge>
                  </div>
                  <p className="text-gray-600 mb-4 line-clamp-3" data-testid={`story-description-${index}`}>
                    {story.description}
                  </p>
                  <Button 
                    onClick={() => handleCTAClick(story)}
                    className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-medium transition-all duration-200"
                    data-testid={`story-cta-btn-${index}`}
                  >
                    {story.cta_text}
                    {story.cta_type === 'external' && <ExternalLink className="w-4 h-4 ml-2" />}
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </main>
    </div>
  );
};

// Story Form Component
const StoryForm = ({ story, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    title: story?.title || '',
    image_url: story?.image_url || '',
    description: story?.description || '',
    cta_text: story?.cta_text || '',
    cta_url: story?.cta_url || '',
    cta_type: story?.cta_type || 'internal'
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSave(formData);
  };

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-700">Title *</label>
        <Input
          value={formData.title}
          onChange={(e) => handleChange('title', e.target.value)}
          placeholder="Enter story title"
          required
          data-testid="story-form-title"
        />
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-700">Image URL (optional)</label>
        <Input
          value={formData.image_url}
          onChange={(e) => handleChange('image_url', e.target.value)}
          placeholder="https://example.com/image.jpg"
          type="url"
          data-testid="story-form-image-url"
        />
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-700">Description *</label>
        <Textarea
          value={formData.description}
          onChange={(e) => handleChange('description', e.target.value)}
          placeholder="Enter story description"
          required
          rows={4}
          data-testid="story-form-description"
        />
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-700">CTA Button Text *</label>
        <Input
          value={formData.cta_text}
          onChange={(e) => handleChange('cta_text', e.target.value)}
          placeholder="Learn More"
          required
          data-testid="story-form-cta-text"
        />
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-700">CTA Type *</label>
        <Select 
          value={formData.cta_type} 
          onValueChange={(value) => handleChange('cta_type', value)}
        >
          <SelectTrigger data-testid="story-form-cta-type">
            <SelectValue placeholder="Select CTA type" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="internal">Internal Route</SelectItem>
            <SelectItem value="external">External URL</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-700">CTA URL *</label>
        <Input
          value={formData.cta_url}
          onChange={(e) => handleChange('cta_url', e.target.value)}
          placeholder={formData.cta_type === 'external' ? 'https://example.com' : '/features'}
          required
          data-testid="story-form-cta-url"
        />
      </div>

      <div className="flex gap-3 pt-4">
        <Button type="submit" className="flex-1 bg-blue-600 hover:bg-blue-700" data-testid="story-form-save-btn">
          {story ? 'Update Story' : 'Create Story'}
        </Button>
        <Button type="button" variant="outline" onClick={onCancel} data-testid="story-form-cancel-btn">
          Cancel
        </Button>
      </div>
    </form>
  );
};

// Admin Panel Component
const AdminPanel = ({ stories, onRefresh, onViewStories }) => {
  const [editingStory, setEditingStory] = useState(null);
  const [showCreateDialog, setShowCreateDialog] = useState(false);

  const handleCreateStory = async (formData) => {
    try {
      await axios.post(`${API}/stories`, formData);
      toast.success('Story created successfully!');
      setShowCreateDialog(false);
      onRefresh();
    } catch (error) {
      toast.error('Failed to create story');
      console.error('Error creating story:', error);
    }
  };

  const handleUpdateStory = async (formData) => {
    try {
      await axios.put(`${API}/stories/${editingStory.id}`, formData);
      toast.success('Story updated successfully!');
      setEditingStory(null);
      onRefresh();
    } catch (error) {
      toast.error('Failed to update story');
      console.error('Error updating story:', error);
    }
  };

  const handleDeleteStory = async (storyId) => {
    if (window.confirm('Are you sure you want to delete this story?')) {
      try {
        await axios.delete(`${API}/stories/${storyId}`);
        toast.success('Story deleted successfully!');
        onRefresh();
      } catch (error) {
        toast.error('Failed to delete story');
        console.error('Error deleting story:', error);
      }
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Story Management</h1>
              <p className="text-gray-600">Create and manage your stories</p>
            </div>
            <div className="flex gap-3">
              <Button onClick={onViewStories} variant="outline" data-testid="view-stories-btn">
                <Eye className="w-4 h-4 mr-2" />
                View Stories
              </Button>
              <Dialog open={showCreateDialog} onOpenChange={setShowCreateDialog}>
                <DialogTrigger asChild>
                  <Button className="bg-blue-600 hover:bg-blue-700" data-testid="create-story-btn">
                    <Plus className="w-4 h-4 mr-2" />
                    Create Story
                  </Button>
                </DialogTrigger>
                <DialogContent className="max-w-2xl">
                  <DialogHeader>
                    <DialogTitle>Create New Story</DialogTitle>
                  </DialogHeader>
                  <StoryForm
                    onSave={handleCreateStory}
                    onCancel={() => setShowCreateDialog(false)}
                  />
                </DialogContent>
              </Dialog>
            </div>
          </div>
        </div>
      </header>

      {/* Stories List */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {stories.length === 0 ? (
          <div className="text-center py-16" data-testid="no-stories-admin">
            <div className="w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-6">
              <Plus className="w-12 h-12 text-gray-400" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">No Stories Created</h3>
            <p className="text-gray-600 mb-6">Start by creating your first story</p>
            <Button 
              onClick={() => setShowCreateDialog(true)} 
              className="bg-blue-600 hover:bg-blue-700"
              data-testid="create-first-story-admin-btn"
            >
              <Plus className="w-4 h-4 mr-2" />
              Create Story
            </Button>
          </div>
        ) : (
          <div className="grid gap-4">
            {stories.map((story, index) => (
              <Card key={story.id} className="bg-white" data-testid={`admin-story-card-${index}`}>
                <CardContent className="p-6">
                  <div className="flex items-start gap-4">
                    {story.image_url && (
                      <img 
                        src={story.image_url} 
                        alt={story.title}
                        className="w-20 h-20 object-cover rounded-lg flex-shrink-0"
                        data-testid={`admin-story-image-${index}`}
                      />
                    )}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="text-lg font-semibold text-gray-900" data-testid={`admin-story-title-${index}`}>
                          {story.title}
                        </h3>
                        <div className="flex gap-2">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => setEditingStory(story)}
                            data-testid={`edit-story-btn-${index}`}
                          >
                            <Edit className="w-4 h-4" />
                          </Button>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleDeleteStory(story.id)}
                            className="text-red-600 hover:text-red-700"
                            data-testid={`delete-story-btn-${index}`}
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      </div>
                      <p className="text-gray-600 mb-3 line-clamp-2" data-testid={`admin-story-description-${index}`}>
                        {story.description}
                      </p>
                      <div className="flex items-center gap-4 text-sm text-gray-500">
                        <span>CTA: {story.cta_text}</span>
                        <Badge variant={story.cta_type === 'external' ? 'secondary' : 'default'}>
                          {story.cta_type}
                        </Badge>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Edit Dialog */}
        {editingStory && (
          <Dialog open={!!editingStory} onOpenChange={() => setEditingStory(null)}>
            <DialogContent className="max-w-2xl">
              <DialogHeader>
                <DialogTitle>Edit Story</DialogTitle>
              </DialogHeader>
              <StoryForm
                story={editingStory}
                onSave={handleUpdateStory}
                onCancel={() => setEditingStory(null)}
              />
            </DialogContent>
          </Dialog>
        )}
      </main>
    </div>
  );
};

// Main App Component
const App = () => {
  const [stories, setStories] = useState([]);
  const [currentView, setCurrentView] = useState('stories'); // 'stories' or 'admin'

  const fetchStories = async () => {
    try {
      const response = await axios.get(`${API}/stories`);
      setStories(response.data);
    } catch (error) {
      console.error('Error fetching stories:', error);
      toast.error('Failed to load stories');
    }
  };

  useEffect(() => {
    fetchStories();
    
    // Set up polling for real-time updates every 30 seconds
    const interval = setInterval(fetchStories, 30000);
    
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="App">
      <BrowserRouter>
        <Toaster />
        {currentView === 'stories' ? (
          <StoriesDisplay 
            stories={stories} 
            onViewAdmin={() => setCurrentView('admin')}
          />
        ) : (
          <AdminPanel 
            stories={stories} 
            onRefresh={fetchStories}
            onViewStories={() => setCurrentView('stories')}
          />
        )}
      </BrowserRouter>
    </div>
  );
};

export default App;