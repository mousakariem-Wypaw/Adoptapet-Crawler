export interface Organization {
  ID?: number;
  Name: string;
  Email?: string;
  Phone?: string;
  Website?: string;
  "Contact Person"?: string;
  Address?: string;
  City?: string;
  State?: string;
  "Postal Code"?: string;
  Country?: string;
  "Pet Types"?: string;
  "Organization Type"?: string;
  Description?: string;
  Facebook?: string;
  Instagram?: string;
  Twitter?: string;
  "Source URL"?: string;
  "Crawled At"?: string;
  Status?: string;
  Notes?: string;
}

export interface Location {
  "State Code": string;
  "State Name": string;
  City: string;
  "Postal Code": string;
  County?: string;
  Latitude?: number;
  Longitude?: number;
  Timezone?: string;
}

export interface PaginatedResponse<T> {
  total: number;
  page: number;
  pages: number;
  limit: number;
  data: T[];
}

export interface CrawlStatus {
  running: boolean;
  progress: number;
  total: number;
  current_postal: string;
  found: number;
  errors: number;
  recent_logs: { level: string; message: string }[];
}

export interface SheetStats {
  total_organizations: number;
  with_email: number;
  without_email: number;
  total_locations: number;
  by_state: Record<string, number>;
}
