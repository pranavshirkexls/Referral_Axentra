import { useState } from "react";
import { Link } from "wouter";
import { 
  Target, 
  TrendingUp, 
  TrendingDown,
  Users, 
  DollarSign, 
  ShoppingCart,
  Eye,
  Calendar,
  Filter,
  Download,
  RefreshCw,
  CheckCircle,
  XCircle,
  Clock,
  AlertCircle,
  BarChart3,
  LineChart,
  PieChart,
  Activity,
  Zap,
  Gift,
  Star,
  MapPin,
  Smartphone,
  Monitor,
  Globe
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Sidebar } from "@/components/sidebar";

export default function ReferralsConversions() {
  const [selectedTimeframe, setSelectedTimeframe] = useState("30d");
  const [selectedProgram, setSelectedProgram] = useState("all");
  const [selectedMetric, setSelectedMetric] = useState("conversion_rate");

  const timeframeOptions = [
    { value: "7d", label: "Last 7 Days" },
    { value: "30d", label: "Last 30 Days" },
    { value: "90d", label: "Last 90 Days" },
    { value: "1y", label: "Last Year" }
  ];

  const programOptions = [
    { value: "all", label: "All Programs" },
    { value: "friends-family", label: "Friends & Family" },
    { value: "influencer", label: "Influencer Program" },
    { value: "affiliate", label: "Affiliate Program" }
  ];

  const metricOptions = [
    { value: "conversion_rate", label: "Conversion Rate" },
    { value: "revenue", label: "Revenue" },
    { value: "traffic", label: "Traffic" },
    { value: "clicks", label: "Clicks" }
  ];

  // Mock data for conversions
  const conversionStats = {
    totalConversions: 1847,
    conversionRate: 12.8,
    averageOrderValue: 89.50,
    totalRevenue: 165245,
    topReferrer: "Sarah Johnson",
    topProduct: "Premium Skincare Set"
  };

  const conversions = [
    {
      id: 1,
      referrer: "Sarah Johnson",
      customer: "Emily Davis",
      product: "Premium Skincare Set",
      orderValue: 125.00,
      commission: 12.50,
      date: "2024-07-09",
      status: "completed",
      source: "Instagram",
      device: "Mobile",
      location: "New York, NY"
    },
    {
      id: 2,
      referrer: "Mike Chen",
      customer: "John Smith",
      product: "Fitness Bundle",
      orderValue: 89.99,
      commission: 8.99,
      date: "2024-07-09",
      status: "pending",
      source: "Twitter",
      device: "Desktop",
      location: "San Francisco, CA"
    },
    {
      id: 3,
      referrer: "Emma Wilson",
      customer: "Lisa Wang",
      product: "Home Essentials Kit",
      orderValue: 65.50,
      commission: 6.55,
      date: "2024-07-08",
      status: "completed",
      source: "Email",
      device: "Mobile",
      location: "Los Angeles, CA"
    },
    {
      id: 4,
      referrer: "David Lee",
      customer: "Maria Garcia",
      product: "Tech Accessories",
      orderValue: 45.00,
      commission: 4.50,
      date: "2024-07-08",
      status: "completed",
      source: "Facebook",
      device: "Tablet",
      location: "Miami, FL"
    },
    {
      id: 5,
      referrer: "Lisa Rodriguez",
      customer: "Alex Johnson",
      product: "Wellness Collection",
      orderValue: 150.75,
      commission: 15.08,
      date: "2024-07-07",
      status: "refunded",
      source: "Instagram",
      device: "Mobile",
      location: "Chicago, IL"
    }
  ];

  const conversionFunnel = [
    { stage: "Clicks", count: 14425, percentage: 100 },
    { stage: "Landing Page Views", count: 12890, percentage: 89.4 },
    { stage: "Product Views", count: 8750, percentage: 60.6 },
    { stage: "Add to Cart", count: 3420, percentage: 23.7 },
    { stage: "Checkout Started", count: 2180, percentage: 15.1 },
    { stage: "Conversions", count: 1847, percentage: 12.8 }
  ];

  const topSources = [
    { name: "Instagram", conversions: 684, rate: 15.2 },
    { name: "Facebook", conversions: 523, rate: 12.8 },
    { name: "Email", conversions: 456, rate: 18.9 },
    { name: "Twitter", conversions: 184, rate: 9.4 }
  ];

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed":
        return "bg-green-100 text-green-800";
      case "pending":
        return "bg-yellow-100 text-yellow-800";
      case "refunded":
        return "bg-red-100 text-red-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="w-4 h-4" />;
      case "pending":
        return <Clock className="w-4 h-4" />;
      case "refunded":
        return <XCircle className="w-4 h-4" />;
      default:
        return <AlertCircle className="w-4 h-4" />;
    }
  };

  const getDeviceIcon = (device: string) => {
    switch (device) {
      case "Mobile":
        return <Smartphone className="w-4 h-4" />;
      case "Desktop":
        return <Monitor className="w-4 h-4" />;
      case "Tablet":
        return <Smartphone className="w-4 h-4" />;
      default:
        return <Globe className="w-4 h-4" />;
    }
  };

  return (
    <div className="min-h-screen flex bg-gray-50">
      <Sidebar />
      <main className="flex-1 flex flex-col">
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-black">Conversions</h2>
              <p className="text-sm text-gray-600 mt-1">Track referral conversions and optimize performance</p>
            </div>
            <div className="flex items-center space-x-4">
              <Select value={selectedTimeframe} onValueChange={setSelectedTimeframe}>
                <SelectTrigger className="w-40">
                  <SelectValue placeholder="Select timeframe" />
                </SelectTrigger>
                <SelectContent>
                  {timeframeOptions.map((option) => (
                    <SelectItem key={option.value} value={option.value}>
                      {option.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button variant="outline" className="border-black text-black hover:bg-gray-50">
                <RefreshCw className="h-4 w-4 mr-2" />
                Refresh
              </Button>
              <Button variant="outline" className="border-black text-black hover:bg-gray-50">
                <Download className="h-4 w-4 mr-2" />
                Export
              </Button>
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="flex-1 p-6">
          <Tabs defaultValue="overview" className="space-y-6">
            <TabsList className="grid w-full grid-cols-5">
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="conversions">All Conversions</TabsTrigger>
              <TabsTrigger value="funnel">Conversion Funnel</TabsTrigger>
              <TabsTrigger value="sources">Traffic Sources</TabsTrigger>
              <TabsTrigger value="optimization">Optimization</TabsTrigger>
            </TabsList>

            <TabsContent value="overview" className="space-y-6">
              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-6">
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Total Conversions</CardTitle>
                    <Target className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{conversionStats.totalConversions.toLocaleString()}</div>
                    <p className="text-xs text-muted-foreground">
                      <TrendingUp className="inline w-3 h-3 mr-1" />
                      +18.2% from last period
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Conversion Rate</CardTitle>
                    <Activity className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{conversionStats.conversionRate}%</div>
                    <p className="text-xs text-muted-foreground">
                      <TrendingUp className="inline w-3 h-3 mr-1" />
                      +2.1% from last period
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Average Order Value</CardTitle>
                    <DollarSign className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">${conversionStats.averageOrderValue}</div>
                    <p className="text-xs text-muted-foreground">
                      <TrendingUp className="inline w-3 h-3 mr-1" />
                      +5.4% from last period
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Total Revenue</CardTitle>
                    <ShoppingCart className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">${conversionStats.totalRevenue.toLocaleString()}</div>
                    <p className="text-xs text-muted-foreground">
                      <TrendingUp className="inline w-3 h-3 mr-1" />
                      +24.8% from last period
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Top Referrer</CardTitle>
                    <Star className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-lg font-bold">{conversionStats.topReferrer}</div>
                    <p className="text-xs text-muted-foreground">
                      284 conversions
                    </p>
                  </CardContent>
                </Card>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">Top Product</CardTitle>
                    <Gift className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-lg font-bold truncate">{conversionStats.topProduct}</div>
                    <p className="text-xs text-muted-foreground">
                      156 conversions
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Recent Conversions */}
              <Card>
                <CardHeader>
                  <CardTitle>Recent Conversions</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {conversions.slice(0, 5).map((conversion) => (
                      <div key={conversion.id} className="flex items-center justify-between p-4 border rounded-lg">
                        <div className="flex items-center space-x-4">
                          <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
                            <Target className="w-5 h-5 text-green-600" />
                          </div>
                          <div>
                            <p className="font-medium">{conversion.customer}</p>
                            <p className="text-sm text-gray-600">via {conversion.referrer}</p>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="font-medium">{conversion.product}</p>
                          <p className="text-sm text-gray-600">${conversion.orderValue}</p>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Badge className={getStatusColor(conversion.status)}>
                            {getStatusIcon(conversion.status)}
                            <span className="ml-1 capitalize">{conversion.status}</span>
                          </Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="conversions" className="space-y-6">
              {/* Filters */}
              <div className="flex items-center space-x-4">
                <Select value={selectedProgram} onValueChange={setSelectedProgram}>
                  <SelectTrigger className="w-48">
                    <SelectValue placeholder="Select program" />
                  </SelectTrigger>
                  <SelectContent>
                    {programOptions.map((option) => (
                      <SelectItem key={option.value} value={option.value}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <Input placeholder="Search conversions..." className="max-w-sm" />
              </div>

              {/* Conversions Table */}
              <Card>
                <CardHeader>
                  <CardTitle>All Conversions</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="border-b">
                          <th className="text-left p-3">Customer</th>
                          <th className="text-left p-3">Referrer</th>
                          <th className="text-left p-3">Product</th>
                          <th className="text-left p-3">Order Value</th>
                          <th className="text-left p-3">Commission</th>
                          <th className="text-left p-3">Source</th>
                          <th className="text-left p-3">Device</th>
                          <th className="text-left p-3">Status</th>
                          <th className="text-left p-3">Date</th>
                        </tr>
                      </thead>
                      <tbody>
                        {conversions.map((conversion) => (
                          <tr key={conversion.id} className="border-b hover:bg-gray-50">
                            <td className="p-3">
                              <div>
                                <p className="font-medium">{conversion.customer}</p>
                                <p className="text-sm text-gray-600 flex items-center">
                                  <MapPin className="w-3 h-3 mr-1" />
                                  {conversion.location}
                                </p>
                              </div>
                            </td>
                            <td className="p-3">
                              <span className="text-sm">{conversion.referrer}</span>
                            </td>
                            <td className="p-3">
                              <span className="text-sm">{conversion.product}</span>
                            </td>
                            <td className="p-3">
                              <span className="font-medium">${conversion.orderValue}</span>
                            </td>
                            <td className="p-3">
                              <span className="text-sm">${conversion.commission}</span>
                            </td>
                            <td className="p-3">
                              <span className="text-sm">{conversion.source}</span>
                            </td>
                            <td className="p-3">
                              <div className="flex items-center">
                                {getDeviceIcon(conversion.device)}
                                <span className="ml-2 text-sm">{conversion.device}</span>
                              </div>
                            </td>
                            <td className="p-3">
                              <Badge className={getStatusColor(conversion.status)}>
                                {getStatusIcon(conversion.status)}
                                <span className="ml-1 capitalize">{conversion.status}</span>
                              </Badge>
                            </td>
                            <td className="p-3">
                              <span className="text-sm">{conversion.date}</span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="funnel" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Conversion Funnel</CardTitle>
                  <p className="text-sm text-gray-600">Track how visitors move through your referral funnel</p>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {conversionFunnel.map((stage, index) => (
                      <div key={stage.stage} className="relative">
                        <div className="flex items-center justify-between p-4 border rounded-lg">
                          <div className="flex items-center space-x-4">
                            <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-sm font-medium">
                              {index + 1}
                            </div>
                            <div>
                              <h3 className="font-medium">{stage.stage}</h3>
                              <p className="text-sm text-gray-600">{stage.count.toLocaleString()} users</p>
                            </div>
                          </div>
                          <div className="text-right">
                            <p className="text-lg font-semibold">{stage.percentage}%</p>
                            {index > 0 && (
                              <p className="text-sm text-gray-600">
                                -{(100 - stage.percentage).toFixed(1)}% drop-off
                              </p>
                            )}
                          </div>
                        </div>
                        <div className="mt-2">
                          <Progress value={stage.percentage} className="h-2" />
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="sources" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Traffic Sources</CardTitle>
                  <p className="text-sm text-gray-600">Analyze conversion performance by traffic source</p>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {topSources.map((source) => (
                      <div key={source.name} className="border rounded-lg p-4">
                        <div className="flex items-center justify-between mb-3">
                          <h3 className="font-medium">{source.name}</h3>
                          <Badge>{source.rate}% conversion rate</Badge>
                        </div>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>Conversions</span>
                            <span className="font-medium">{source.conversions}</span>
                          </div>
                          <Progress value={(source.conversions / conversionStats.totalConversions) * 100} className="h-2" />
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="optimization" className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Conversion Optimization</CardTitle>
                  <p className="text-sm text-gray-600">Recommendations to improve your conversion rates</p>
                </CardHeader>
                <CardContent className="space-y-4">
                  <Alert>
                    <Zap className="h-4 w-4" />
                    <AlertDescription>
                      <strong>Quick Win:</strong> Mobile conversion rate is 23% lower than desktop. Consider optimizing mobile checkout experience.
                    </AlertDescription>
                  </Alert>
                  <Alert>
                    <Target className="h-4 w-4" />
                    <AlertDescription>
                      <strong>Opportunity:</strong> Email referrals have highest conversion rate (18.9%). Consider promoting email sharing more prominently.
                    </AlertDescription>
                  </Alert>
                  <Alert>
                    <TrendingUp className="h-4 w-4" />
                    <AlertDescription>
                      <strong>Growth:</strong> Cart abandonment rate is 68%. Implement retargeting campaigns for referral traffic.
                    </AlertDescription>
                  </Alert>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      </main>
    </div>
  );
}