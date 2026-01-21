import { Switch, Route, Link } from "wouter";
import ReferralsDashboard from "@/pages/index";
import Analytics from "@/pages/analytics";
import ActiveReferrers from "@/pages/active-referrers";
import ConversionRate from "@/pages/conversion-rate";
import Conversions from "@/pages/conversions";
import CustomerFacing from "@/pages/customer-facing";
import DetailedAnalytics from "@/pages/detailed-analytics";
import Payouts from "@/pages/payouts";
import Program from "@/pages/program";
import Referrals from "@/pages/referrals";
import ReferrerDetails from "@/pages/referrer-details";
import Referrers from "@/pages/referrers";
import Settings from "@/pages/settings";
import TotalReferrals from "@/pages/total-referrals";
import TotalRevenue from "@/pages/total-revenue";
import UiCustomizationNew from "@/pages/ui-customization-new";

function App() {
    return (
        <div className="min-h-screen bg-background font-sans antialiased text-foreground">
            <Switch>
                <Route path="/" component={ReferralsDashboard} />
                <Route path="/metrics/active-referrers" component={ActiveReferrers} />
                <Route path="/referrals/analytics" component={Analytics} />
                <Route path="/metrics/conversion-rate" component={ConversionRate} />
                <Route path="/metrics/conversions" component={Conversions} />
                <Route path="/customer-view" component={CustomerFacing} />
                <Route path="/analytics/detailed" component={DetailedAnalytics} />
                <Route path="/referrals/payouts" component={Payouts} />
                <Route path="/referrals/program" component={Program} />
                <Route path="/referrals/list" component={Referrals} />
                <Route path="/referrals/referrers/:id" component={ReferrerDetails} />
                <Route path="/referrals/referrers" component={Referrers} />
                <Route path="/referrals/settings" component={Settings} />
                <Route path="/metrics/total-referrals" component={TotalReferrals} />
                <Route path="/metrics/total-revenue" component={TotalRevenue} />
                <Route path="/settings/ui" component={UiCustomizationNew} />

                <Route>
                    <div className="flex h-screen items-center justify-center">
                        <div className="text-center">
                            <h1 className="text-4xl font-bold">404</h1>
                            <p className="mt-2 text-muted-foreground">Page not found</p>
                            <Link href="/">
                                <a className="mt-4 text-primary hover:underline">Go Home</a>
                            </Link>
                        </div>
                    </div>
                </Route>
            </Switch>
        </div>
    );
}

export default App;
