import { useState } from "react";
import { Link, useParams } from "wouter";
import { ArrowLeft, Star, CheckCircle, XCircle, MapPin, Clock, Mail, Phone, MessageSquare, ExternalLink, Edit, Gift, DollarSign, TrendingUp, Users, Calendar, Award, Target, Share2, Send, Zap, BarChart3, Activity } from "lucide-react";
import { FaFacebook, FaTwitter, FaInstagram, FaLinkedin, FaYoutube, FaTiktok } from "react-icons/fa";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Sidebar } from "@/components/sidebar";

export default function ReferrerDetails() {
  const { id } = useParams();
  const [showContactModal, setShowContactModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [showBonusModal, setShowBonusModal] = useState(false);
  const [contactMessage, setContactMessage] = useState("");
  const [contactMethod, setContactMethod] = useState("");
  const [bonusAmount, setBonusAmount] = useState("");
  const [bonusReason, setBonusReason] = useState("");
  const [editForm, setEditForm] = useState({
    name: "",
    email: "",
    phone: "",
    tier: "",
    paymentMethod: ""
  });

  // Mock referrer data (in a real app, this would be fetched based on ID)
  const referrer = {
    id: id || "1",
    name: "Sarah Johnson",
    email: "sarah.johnson@example.com",
    phone: "+1 (555) 123-4567",
    avatar: "/api/placeholder/80/80",
    status: "active",
    tier: "gold",
    totalEarnings: "2,480",
    totalReferrals: 47,
    successfulReferrals: 32,
    conversionRate: 68,
    averageOrderValue: 156,
    totalRevenue: 4992,
    revenuePerReferral: 156,
    location: "New York, NY",
    joinDate: "2024-01-15",
    lastActivity: "2 hours ago",
    preferredMethod: "PayPal",
    socialMedia: {
      facebook: "@sarahjohnson",
      twitter: "@sarah_j_ny",
      instagram: "@sarahj_lifestyle",
      linkedin: "sarah-johnson-ny",
      youtube: "SarahJLifestyle",
      tiktok: "@sarahj_tips"
    },
    activityHistory: [
      { date: "2024-07-21", action: "Successful Referral", details: "John Smith purchased Premium Plan", amount: 89, type: "conversion" },
      { date: "2024-07-20", action: "Social Media Share", details: "Shared referral link on Instagram story", amount: 0, type: "promotion" },
      { date: "2024-07-19", action: "Referral Click", details: "5 users clicked referral link", amount: 0, type: "traffic" },
      { date: "2024-07-18", action: "Successful Referral", details: "Maria Garcia purchased Starter Plan", amount: 49, type: "conversion" },
      { date: "2024-07-17", action: "Commission Payout", details: "Monthly commission payment processed", amount: 280, type: "payout" },
      { date: "2024-07-16", action: "Tier Upgrade", details: "Promoted to Gold tier", amount: 0, type: "milestone" },
      { date: "2024-07-15", action: "Social Media Share", details: "Posted about product on Facebook", amount: 0, type: "promotion" }
    ],
    monthlyMetrics: [
      { month: "Jan", referrals: 8, revenue: 672, earnings: 134 },
      { month: "Feb", referrals: 12, revenue: 1008, earnings: 202 },
      { month: "Mar", referrals: 6, revenue: 504, earnings: 101 },
      { month: "Apr", referrals: 9, revenue: 756, earnings: 151 },
      { month: "May", referrals: 7, revenue: 588, earnings: 118 },
      { month: "Jun", referrals: 5, revenue: 420, earnings: 84 }
    ]
  };

  // Initialize edit form with current referrer data
  const initializeEditForm = () => {
    setEditForm({
      name: referrer.name,
      email: referrer.email,
      phone: referrer.phone,
      tier: referrer.tier,
      paymentMethod: referrer.preferredMethod
    });
  };

  const handleEditProfile = () => {
    initializeEditForm();
    setShowEditModal(true);
  };

  const handleSaveProfile = () => {
    console.log("Saving profile changes:", editForm);
    setShowEditModal(false);
  };

  const handleSendBonus = () => {
    if (!bonusAmount || !bonusReason) return;
    console.log(`Sending $${bonusAmount} bonus to ${referrer.name} for: ${bonusReason}`);
    setBonusAmount("");
    setBonusReason("");
    setShowBonusModal(false);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return "bg-green-100 text-green-800";
      case 'inactive': return "bg-red-100 text-red-800";
      case 'pending': return "bg-yellow-100 text-yellow-800";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  const getTierColor = (tier: string) => {
    switch (tier) {
      case 'bronze': return "bg-orange-100 text-orange-800";
      case 'silver': return "bg-gray-100 text-gray-800";
      case 'gold': return "bg-yellow-100 text-yellow-800";
      case 'platinum': return "bg-purple-100 text-purple-800";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'conversion': return <DollarSign className="w-4 h-4 text-green-600" />;
      case 'promotion': return <Share2 className="w-4 h-4 text-blue-600" />;
      case 'traffic': return <TrendingUp className="w-4 h-4 text-purple-600" />;
      case 'payout': return <Award className="w-4 h-4 text-yellow-600" />;
      case 'milestone': return <Target className="w-4 h-4 text-red-600" />;
      default: return <Activity className="w-4 h-4 text-gray-600" />;
    }
  };

  const getSocialIcon = (platform: string) => {
    switch (platform.toLowerCase()) {
      case 'facebook': return <FaFacebook className="w-5 h-5 text-blue-600" />;
      case 'twitter': return <FaTwitter className="w-5 h-5 text-blue-400" />;
      case 'instagram': return <FaInstagram className="w-5 h-5 text-pink-600" />;
      case 'linkedin': return <FaLinkedin className="w-5 h-5 text-blue-700" />;
      case 'youtube': return <FaYoutube className="w-5 h-5 text-red-600" />;
      case 'tiktok': return <FaTiktok className="w-5 h-5 text-black" />;
      default: return <Share2 className="w-5 h-5 text-gray-600" />;
    }
  };

  const getContactMethodIcon = (method: string) => {
    switch (method) {
      case 'email': return <Mail className="w-4 h-4" />;
      case 'sms': return <Phone className="w-4 h-4" />;
      case 'whatsapp': return <MessageSquare className="w-4 h-4" />;
      case 'facebook': return <FaFacebook className="w-4 h-4" />;
      case 'twitter': return <FaTwitter className="w-4 h-4" />;
      case 'instagram': return <FaInstagram className="w-4 h-4" />;
      case 'linkedin': return <FaLinkedin className="w-4 h-4" />;
      default: return <Send className="w-4 h-4" />;
    }
  };

  const handleSendMessage = () => {
    console.log(`Sending message via ${contactMethod} to ${referrer.name}: ${contactMessage}`);
    setShowContactModal(false);
    setContactMessage("");
    setContactMethod("");
  };

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar />
      <main className="flex-1">
        <div className="p-8">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center space-x-4">
              <Link href="/referrals/referrers">
                <Button variant="outline" size="sm">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Referrers
                </Button>
              </Link>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">Referrer Profile</h1>
                <p className="text-gray-600">Comprehensive referrer performance and management</p>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <Button variant="outline" onClick={() => setShowContactModal(true)}>
                <Mail className="w-4 h-4 mr-2" />
                Contact Referrer
              </Button>
              <Button variant="outline" onClick={handleEditProfile}>
                <Edit className="w-4 h-4 mr-2" />
                Edit Profile
              </Button>
              <Button onClick={() => setShowBonusModal(true)}>
                <Gift className="w-4 h-4 mr-2" />
                Send Bonus
              </Button>
            </div>
          </div>

          {/* Referrer Header Card */}
          <Card className="mb-8">
            <CardContent className="p-8">
              <div className="flex items-start justify-between">
                <div className="flex items-center space-x-6">
                  <Avatar className="w-20 h-20">
                    <AvatarImage src={referrer.avatar} />
                    <AvatarFallback className="text-xl">{referrer.name.split(' ').map(n => n[0]).join('')}</AvatarFallback>
                  </Avatar>
                  <div>
                    <h2 className="text-2xl font-bold text-gray-900">{referrer.name}</h2>
                    <p className="text-gray-600 mb-2">{referrer.email}</p>
                    <p className="text-gray-600 mb-4">{referrer.phone}</p>
                    <div className="flex items-center space-x-4">
                      <Badge className={getStatusColor(referrer.status)}>
                        {referrer.status === 'active' ? <CheckCircle className="w-3 h-3 mr-1" /> : <XCircle className="w-3 h-3 mr-1" />}
                        {referrer.status.charAt(0).toUpperCase() + referrer.status.slice(1)}
                      </Badge>
                      <Badge className={getTierColor(referrer.tier)}>
                        <Star className="w-3 h-3 mr-1" />
                        {referrer.tier.charAt(0).toUpperCase() + referrer.tier.slice(1)} Tier
                      </Badge>
                      <div className="flex items-center text-sm text-gray-600">
                        <MapPin className="w-4 h-4 mr-1" />
                        {referrer.location}
                      </div>
                      <div className="flex items-center text-sm text-gray-600">
                        <Clock className="w-4 h-4 mr-1" />
                        Last active {referrer.lastActivity}
                      </div>
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-3xl font-bold text-green-600">${referrer.totalEarnings}</div>
                  <div className="text-sm text-gray-600">Total Earnings</div>
                  <div className="text-lg font-semibold text-gray-900 mt-2">{referrer.totalReferrals}</div>
                  <div className="text-sm text-gray-600">Total Referrals</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Key Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Conversion Rate</p>
                    <p className="text-2xl font-bold text-gray-900">{referrer.conversionRate}%</p>
                  </div>
                  <Target className="w-8 h-8 text-blue-600" />
                </div>
                <Progress value={referrer.conversionRate} className="mt-3" />
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Revenue Generated</p>
                    <p className="text-2xl font-bold text-gray-900">${referrer.totalRevenue.toLocaleString()}</p>
                  </div>
                  <DollarSign className="w-8 h-8 text-green-600" />
                </div>
                <p className="text-sm text-gray-600 mt-2">+12% vs last month</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Revenue per Referral</p>
                    <p className="text-2xl font-bold text-gray-900">${referrer.revenuePerReferral}</p>
                  </div>
                  <BarChart3 className="w-8 h-8 text-purple-600" />
                </div>
                <p className="text-sm text-gray-600 mt-2">Above average</p>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Successful Referrals</p>
                    <p className="text-2xl font-bold text-gray-900">{referrer.successfulReferrals}</p>
                  </div>
                  <Users className="w-8 h-8 text-orange-600" />
                </div>
                <p className="text-sm text-gray-600 mt-2">of {referrer.totalReferrals} total</p>
              </CardContent>
            </Card>
          </div>

          {/* Main Content Tabs */}
          <Tabs defaultValue="activity" className="space-y-6">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="activity">Activity Timeline</TabsTrigger>
              <TabsTrigger value="performance">Performance Analytics</TabsTrigger>
              <TabsTrigger value="social">Social Media</TabsTrigger>
            </TabsList>

            <TabsContent value="activity" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Activity className="w-5 h-5 mr-2" />
                    Activity Timeline
                  </CardTitle>
                  <p className="text-sm text-gray-600">Complete history of referrer activities and milestones</p>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {referrer.activityHistory.map((activity, index) => (
                      <div key={index} className="flex items-start space-x-4 p-4 bg-gray-50 rounded-lg">
                        <div className="flex-shrink-0 w-8 h-8 bg-white rounded-full flex items-center justify-center border">
                          {getActivityIcon(activity.type)}
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center justify-between">
                            <h4 className="font-medium text-gray-900">{activity.action}</h4>
                            <div className="flex items-center space-x-2">
                              {activity.amount > 0 && (
                                <span className="text-sm font-medium text-green-600">+${activity.amount}</span>
                              )}
                              <span className="text-sm text-gray-600">{new Date(activity.date).toLocaleDateString()}</span>
                            </div>
                          </div>
                          <p className="text-sm text-gray-600 mt-1">{activity.details}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="performance" className="space-y-6">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <Card>
                  <CardHeader>
                    <CardTitle>Monthly Performance</CardTitle>
                    <p className="text-sm text-gray-600">Referrals and revenue trends over time</p>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {referrer.monthlyMetrics.map((metric, index) => (
                        <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                          <div>
                            <p className="font-medium">{metric.month} 2024</p>
                            <p className="text-sm text-gray-600">{metric.referrals} referrals</p>
                          </div>
                          <div className="text-right">
                            <p className="font-semibold text-green-600">${metric.revenue}</p>
                            <p className="text-sm text-gray-600">${metric.earnings} earned</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader>
                    <CardTitle>Performance Insights</CardTitle>
                    <p className="text-sm text-gray-600">Key performance indicators and trends</p>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="p-4 bg-green-50 rounded-lg">
                      <h4 className="font-medium text-green-800">Top Performer</h4>
                      <p className="text-sm text-green-700">Conversion rate 15% above average</p>
                    </div>
                    <div className="p-4 bg-blue-50 rounded-lg">
                      <h4 className="font-medium text-blue-800">Social Media Expert</h4>
                      <p className="text-sm text-blue-700">85% of referrals from social channels</p>
                    </div>
                    <div className="p-4 bg-purple-50 rounded-lg">
                      <h4 className="font-medium text-purple-800">Revenue Impact</h4>
                      <p className="text-sm text-purple-700">Generated $4,992 in total revenue</p>
                    </div>
                    <div className="p-4 bg-orange-50 rounded-lg">
                      <h4 className="font-medium text-orange-800">Growth Trend</h4>
                      <p className="text-sm text-orange-700">12% month-over-month growth</p>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            <TabsContent value="social" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <Share2 className="w-5 h-5 mr-2" />
                    Social Media Channels
                  </CardTitle>
                  <p className="text-sm text-gray-600">Connect and engage across all social platforms</p>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {Object.entries(referrer.socialMedia).map(([platform, handle]) => (
                      <div key={platform} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                        <div className="flex items-center space-x-3">
                          {getSocialIcon(platform)}
                          <div>
                            <p className="font-medium capitalize">{platform}</p>
                            <p className="text-sm text-gray-600">{handle}</p>
                          </div>
                        </div>
                        <div className="flex space-x-2">
                          <Button variant="outline" size="sm">
                            <ExternalLink className="w-3 h-3 mr-1" />
                            View
                          </Button>
                          <Button variant="outline" size="sm">
                            <MessageSquare className="w-3 h-3 mr-1" />
                            Contact
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>


          </Tabs>
        </div>
      </main>

      {/* Enhanced Contact Modal */}
      <Dialog open={showContactModal} onOpenChange={setShowContactModal}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Contact {referrer.name}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label>Select Communication Method</Label>
              <Select value={contactMethod} onValueChange={setContactMethod}>
                <SelectTrigger>
                  <SelectValue placeholder="Choose how to send your message" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="email">
                    <div className="flex items-center space-x-2">
                      <Mail className="w-4 h-4" />
                      <span>Email - {referrer.email}</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="sms">
                    <div className="flex items-center space-x-2">
                      <Phone className="w-4 h-4" />
                      <span>SMS - {referrer.phone}</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="whatsapp">
                    <div className="flex items-center space-x-2">
                      <MessageSquare className="w-4 h-4" />
                      <span>WhatsApp - {referrer.phone}</span>
                    </div>
                  </SelectItem>
                  {Object.entries(referrer.socialMedia).map(([platform, handle]) => (
                    <SelectItem key={platform} value={platform}>
                      <div className="flex items-center space-x-2">
                        {getSocialIcon(platform)}
                        <span>{platform.charAt(0).toUpperCase() + platform.slice(1)} - {handle}</span>
                      </div>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="message">Message</Label>
              <Textarea
                id="message"
                placeholder="Type your message here..."
                value={contactMessage}
                onChange={(e) => setContactMessage(e.target.value)}
                rows={4}
              />
            </div>

            {contactMethod && (
              <div className="p-3 bg-blue-50 rounded-lg">
                <div className="flex items-center space-x-2 text-blue-800">
                  {getContactMethodIcon(contactMethod)}
                  <span className="text-sm font-medium">
                    Message will be sent via {contactMethod.charAt(0).toUpperCase() + contactMethod.slice(1)}
                  </span>
                </div>
              </div>
            )}

            <div className="flex justify-end space-x-3">
              <Button variant="outline" onClick={() => setShowContactModal(false)}>
                Cancel
              </Button>
              <Button onClick={handleSendMessage} disabled={!contactMessage.trim() || !contactMethod}>
                <Send className="w-4 h-4 mr-2" />
                Send Message
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Edit Profile Modal */}
      <Dialog open={showEditModal} onOpenChange={setShowEditModal}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Edit Referrer Profile</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="name">Full Name</Label>
                <Input
                  id="name"
                  value={editForm.name}
                  onChange={(e) => setEditForm({ ...editForm, name: e.target.value })}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="tier">Tier</Label>
                <Select value={editForm.tier} onValueChange={(value) => setEditForm({ ...editForm, tier: value })}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select tier" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="bronze">Bronze</SelectItem>
                    <SelectItem value="silver">Silver</SelectItem>
                    <SelectItem value="gold">Gold</SelectItem>
                    <SelectItem value="platinum">Platinum</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                type="email"
                value={editForm.email}
                onChange={(e) => setEditForm({ ...editForm, email: e.target.value })}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="phone">Phone</Label>
              <Input
                id="phone"
                value={editForm.phone}
                onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="paymentMethod">Payment Method</Label>
              <Select value={editForm.paymentMethod} onValueChange={(value) => setEditForm({ ...editForm, paymentMethod: value })}>
                <SelectTrigger>
                  <SelectValue placeholder="Select payment method" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="PayPal">PayPal</SelectItem>
                  <SelectItem value="Bank Transfer">Bank Transfer</SelectItem>
                  <SelectItem value="Check">Check</SelectItem>
                  <SelectItem value="Digital Wallet">Digital Wallet</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="flex justify-end space-x-3">
              <Button variant="outline" onClick={() => setShowEditModal(false)}>
                Cancel
              </Button>
              <Button onClick={handleSaveProfile}>
                <Edit className="w-4 h-4 mr-2" />
                Save Changes
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Send Bonus Modal */}
      <Dialog open={showBonusModal} onOpenChange={setShowBonusModal}>
        <DialogContent className="max-w-lg">
          <DialogHeader>
            <DialogTitle>Send Bonus to {referrer.name}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="bonusAmount">Bonus Amount ($)</Label>
              <Input
                id="bonusAmount"
                type="number"
                placeholder="Enter amount"
                value={bonusAmount}
                onChange={(e) => setBonusAmount(e.target.value)}
              />
            </div>
            
            <div className="space-y-2">
              <Label htmlFor="bonusReason">Reason for Bonus</Label>
              <Select value={bonusReason} onValueChange={setBonusReason}>
                <SelectTrigger>
                  <SelectValue placeholder="Select reason" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="performance">Outstanding Performance</SelectItem>
                  <SelectItem value="milestone">Milestone Achievement</SelectItem>
                  <SelectItem value="loyalty">Loyalty Reward</SelectItem>
                  <SelectItem value="seasonal">Seasonal Bonus</SelectItem>
                  <SelectItem value="custom">Custom Reason</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {bonusAmount && bonusReason && (
              <div className="p-3 bg-green-50 rounded-lg">
                <div className="flex items-center space-x-2 text-green-800">
                  <Gift className="w-4 h-4" />
                  <span className="text-sm font-medium">
                    ${bonusAmount} bonus will be sent for: {bonusReason}
                  </span>
                </div>
              </div>
            )}

            <div className="flex justify-end space-x-3">
              <Button variant="outline" onClick={() => setShowBonusModal(false)}>
                Cancel
              </Button>
              <Button onClick={handleSendBonus} disabled={!bonusAmount || !bonusReason}>
                <Gift className="w-4 h-4 mr-2" />
                Send Bonus
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}