import os
import uuid
import xml.etree.ElementTree as ET


def uid() -> str:
    return "{" + str(uuid.uuid4()).upper() + "}"


def card_style(border_color: str = "#DCE3EA", bg_color: str = "#FFFFFF", padding: str = "6", margin: str = "5") -> str:
    return (
        "<zone-style>"
        f"<format attr='border-color' value='{border_color}' />"
        "<format attr='border-style' value='solid' />"
        "<format attr='border-width' value='1' />"
        f"<format attr='background-color' value='{bg_color}' />"
        f"<format attr='padding' value='{padding}' />"
        f"<format attr='margin' value='{margin}' />"
        "</zone-style>"
    )


def banner_style(bg_color: str = "#1B365D", padding: str = "8", margin: str = "5") -> str:
    return (
        "<zone-style>"
        f"<format attr='background-color' value='{bg_color}' />"
        f"<format attr='padding' value='{padding}' />"
        f"<format attr='margin' value='{margin}' />"
        "</zone-style>"
    )


def build_twb(project_dir: str) -> str:
    # Relative directory from tableau/ folder so cloned repos open cleanly anywhere
    data_dir = "data"
    out_dir = os.path.join(project_dir, "tableau")
    os.makedirs(out_dir, exist_ok=True)
    twb_path = os.path.join(out_dir, "Retail_Analytics_Dashboard.twb")

    xml = f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook original-version='18.1' source-build='2026.1.0 (20261.26.0101.0000)' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <document-format-change-manifest>
    <AccessibleZoneTabOrder />
    <AnimationOnByDefault />
    <AutoCreateAndUpdateDSDPhoneLayouts />
    <IntuitiveSorting />
    <MarkAnimation />
    <ObjectModelEncapsulateLegacy />
    <ObjectModelTableType />
    <SchemaViewerObjectModel />
    <SheetIdentifierTracking />
    <WindowsPersistSimpleIdentifiers />
    <WorksheetBackgroundTransparency />
    <ZoneBackgroundTransparency />
  </document-format-change-manifest>
  <preferences>
    <preference name='ui.encoding.shelf.height' value='24' />
    <preference name='ui.shelf.height' value='26' />
  </preferences>
  <style>
    <style-rule element='gridline'>
      <format attr='line-visibility' value='off' />
    </style-rule>
    <style-rule element='zeroline'>
      <format attr='line-visibility' value='off' />
    </style-rule>
  </style>
  <datasources>
    <!-- 1. Category Profitability (Monthly x Category) -->
    <datasource caption='Category Profitability' inline='true' name='federated.ds_profit' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='tableau_category_profitability' name='textscan.profit_conn'>
            <connection class='textscan' directory='{data_dir}' filename='tableau_category_profitability.csv' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.profit_conn' name='tableau_category_profitability.csv' table='[tableau_category_profitability#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='string' name='year_month' ordinal='0' />
            <column datatype='integer' name='order_year' ordinal='1' />
            <column datatype='string' name='category' ordinal='2' />
            <column datatype='integer' name='total_orders' ordinal='3' />
            <column datatype='integer' name='total_units' ordinal='4' />
            <column datatype='real' name='gross_revenue' ordinal='5' />
            <column datatype='real' name='discount_amount' ordinal='6' />
            <column datatype='real' name='net_revenue' ordinal='7' />
            <column datatype='real' name='cogs' ordinal='8' />
            <column datatype='real' name='shipping_cost' ordinal='9' />
            <column datatype='real' name='total_cost' ordinal='10' />
            <column datatype='real' name='net_profit' ordinal='11' />
            <column datatype='real' name='net_margin_pct' ordinal='12' />
          </columns>
        </relation>
        <metadata-records>
          <metadata-record class='capability'>
            <remote-name /><remote-type>0</remote-type>
            <parent-name>[tableau_category_profitability.csv]</parent-name>
            <remote-alias /><aggregation>Count</aggregation><contains-null>true</contains-null>
            <attributes>
              <attribute datatype='string' name='character-set'>&quot;UTF-8&quot;</attribute>
              <attribute datatype='string' name='collation'>&quot;en_US&quot;</attribute>
              <attribute datatype='string' name='field-delimiter'>&quot;,&quot;</attribute>
              <attribute datatype='string' name='header-row'>&quot;true&quot;</attribute>
              <attribute datatype='string' name='locale'>&quot;en_US&quot;</attribute>
            </attributes>
          </metadata-record>
        </metadata-records>
      </connection>
      <aliases enabled='yes' />
      <column caption='Weighted Net Margin (%)' datatype='real' default-format='p0.0%' name='[Calc_Weighted_Margin]' role='measure' type='quantitative'>
        <calculation class='tableau' formula='SUM([net_profit]) / SUM([net_revenue])' />
      </column>
      <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
      <column caption='Year-Month' datatype='string' name='[year_month]' role='dimension' type='nominal' />
      <column caption='Year' datatype='integer' name='[order_year]' role='dimension' type='ordinal' />
      <column caption='Net Revenue ($)' datatype='real' default-format='c&quot;$&quot;#,##0,,.00M;(&quot;$&quot;#,##0,,.00M)' name='[net_revenue]' role='measure' type='quantitative' />
      <column caption='COGS ($)' datatype='real' default-format='c&quot;$&quot;#,##0;(&quot;$&quot;#,##0)' name='[cogs]' role='measure' type='quantitative' />
      <column caption='Shipping Cost ($)' datatype='real' default-format='c&quot;$&quot;#,##0;(&quot;$&quot;#,##0)' name='[shipping_cost]' role='measure' type='quantitative' />
      <column caption='Total Cost ($)' datatype='real' default-format='c&quot;$&quot;#,##0;(&quot;$&quot;#,##0)' name='[total_cost]' role='measure' type='quantitative' />
      <column caption='Net Profit ($)' datatype='real' default-format='c&quot;$&quot;#,##0,,.00M;(&quot;$&quot;#,##0,,.00M)' name='[net_profit]' role='measure' type='quantitative' />
      <column caption='Orders' datatype='integer' default-format='#,##0' name='[total_orders]' role='measure' type='quantitative' />
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
      <object-graph>
        <objects>
          <object caption='tableau_category_profitability.csv' id='profit_OBJ1'>
            <properties context=''>
              <relation connection='textscan.profit_conn' name='tableau_category_profitability.csv' table='[tableau_category_profitability#csv]' type='table' />
            </properties>
          </object>
        </objects>
      </object-graph>
    </datasource>

    <!-- 2. YoY Executive Growth -->
    <datasource caption='YoY Executive Growth' inline='true' name='federated.ds_yoy' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='tableau_yoy_performance' name='textscan.yoy_conn'>
            <connection class='textscan' directory='{data_dir}' filename='tableau_yoy_performance.csv' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.yoy_conn' name='tableau_yoy_performance.csv' table='[tableau_yoy_performance#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='integer' name='order_year' ordinal='0' />
            <column datatype='integer' name='total_orders' ordinal='1' />
            <column datatype='integer' name='active_customers' ordinal='2' />
            <column datatype='real' name='net_revenue' ordinal='3' />
            <column datatype='real' name='total_cost' ordinal='4' />
            <column datatype='real' name='net_profit' ordinal='5' />
            <column datatype='real' name='net_margin_pct' ordinal='6' />
            <column datatype='real' name='aov' ordinal='7' />
            <column datatype='real' name='yoy_revenue_growth_pct' ordinal='8' />
          </columns>
        </relation>
        <metadata-records>
          <metadata-record class='capability'>
            <remote-name /><remote-type>0</remote-type>
            <parent-name>[tableau_yoy_performance.csv]</parent-name>
            <remote-alias /><aggregation>Count</aggregation><contains-null>true</contains-null>
            <attributes>
              <attribute datatype='string' name='character-set'>&quot;UTF-8&quot;</attribute>
              <attribute datatype='string' name='collation'>&quot;en_US&quot;</attribute>
              <attribute datatype='string' name='field-delimiter'>&quot;,&quot;</attribute>
              <attribute datatype='string' name='header-row'>&quot;true&quot;</attribute>
              <attribute datatype='string' name='locale'>&quot;en_US&quot;</attribute>
            </attributes>
          </metadata-record>
        </metadata-records>
      </connection>
      <aliases enabled='yes' />
      <column caption='Year' datatype='integer' name='[order_year]' role='dimension' type='ordinal' />
      <column caption='Annual Revenue ($)' datatype='real' default-format='c&quot;$&quot;#,##0,,.00M' name='[net_revenue]' role='measure' type='quantitative' />
      <column caption='YoY Growth (%)' datatype='real' default-format='+#0.0&quot;%&quot;;-#0.0&quot;%&quot;' name='[yoy_revenue_growth_pct]' role='measure' type='quantitative' />
      <column caption='AOV ($)' datatype='real' default-format='c&quot;$&quot;#,##0.0' name='[aov]' role='measure' type='quantitative' />
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
      <object-graph>
        <objects>
          <object caption='tableau_yoy_performance.csv' id='yoy_OBJ1'>
            <properties context=''>
              <relation connection='textscan.yoy_conn' name='tableau_yoy_performance.csv' table='[tableau_yoy_performance#csv]' type='table' />
            </properties>
          </object>
        </objects>
      </object-graph>
    </datasource>

    <!-- 3. Product Portfolio Quadrant -->
    <datasource caption='Product Portfolio Matrix' inline='true' name='federated.ds_portfolio' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='tableau_product_portfolio' name='textscan.port_conn'>
            <connection class='textscan' directory='{data_dir}' filename='tableau_product_portfolio.csv' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.port_conn' name='tableau_product_portfolio.csv' table='[tableau_product_portfolio#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='string' name='product_id' ordinal='0' />
            <column datatype='string' name='product_name' ordinal='1' />
            <column datatype='string' name='category' ordinal='2' />
            <column datatype='string' name='sub_category' ordinal='3' />
            <column datatype='integer' name='total_orders' ordinal='4' />
            <column datatype='integer' name='units_sold' ordinal='5' />
            <column datatype='real' name='net_revenue' ordinal='6' />
            <column datatype='real' name='net_profit' ordinal='7' />
            <column datatype='real' name='net_margin_pct' ordinal='8' />
            <column datatype='string' name='portfolio_quadrant' ordinal='9' />
          </columns>
        </relation>
        <metadata-records>
          <metadata-record class='capability'>
            <remote-name /><remote-type>0</remote-type>
            <parent-name>[tableau_product_portfolio.csv]</parent-name>
            <remote-alias /><aggregation>Count</aggregation><contains-null>true</contains-null>
            <attributes>
              <attribute datatype='string' name='character-set'>&quot;UTF-8&quot;</attribute>
              <attribute datatype='string' name='collation'>&quot;en_US&quot;</attribute>
              <attribute datatype='string' name='field-delimiter'>&quot;,&quot;</attribute>
              <attribute datatype='string' name='header-row'>&quot;true&quot;</attribute>
              <attribute datatype='string' name='locale'>&quot;en_US&quot;</attribute>
            </attributes>
          </metadata-record>
        </metadata-records>
      </connection>
      <aliases enabled='yes' />
      <column caption='SKU' datatype='string' name='[product_name]' role='dimension' type='nominal' />
      <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
      <column caption='Portfolio Quadrant' datatype='string' name='[portfolio_quadrant]' role='dimension' type='nominal' />
      <column caption='Net Revenue ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[net_revenue]' role='measure' type='quantitative' />
      <column caption='Net Margin (%)' datatype='real' default-format='#0.0&quot;%&quot;' name='[net_margin_pct]' role='measure' type='quantitative' />
      <column caption='Units Sold' datatype='integer' name='[units_sold]' role='measure' type='quantitative' />
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
      <object-graph>
        <objects>
          <object caption='tableau_product_portfolio.csv' id='port_OBJ1'>
            <properties context=''>
              <relation connection='textscan.port_conn' name='tableau_product_portfolio.csv' table='[tableau_product_portfolio#csv]' type='table' />
            </properties>
          </object>
        </objects>
      </object-graph>
    </datasource>

    <!-- 4. Regional & Channel Performance -->
    <datasource caption='Regional &amp; Channel' inline='true' name='federated.ds_region' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='tableau_regional_channel' name='textscan.reg_conn'>
            <connection class='textscan' directory='{data_dir}' filename='tableau_regional_channel.csv' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.reg_conn' name='tableau_regional_channel.csv' table='[tableau_regional_channel#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='string' name='region' ordinal='0' />
            <column datatype='string' name='city' ordinal='1' />
            <column datatype='string' name='acquisition_channel' ordinal='2' />
            <column datatype='string' name='category' ordinal='3' />
            <column datatype='integer' name='active_customers' ordinal='4' />
            <column datatype='integer' name='total_orders' ordinal='5' />
            <column datatype='real' name='net_revenue' ordinal='6' />
            <column datatype='real' name='net_profit' ordinal='7' />
            <column datatype='real' name='net_margin_pct' ordinal='8' />
          </columns>
        </relation>
        <metadata-records>
          <metadata-record class='capability'>
            <remote-name /><remote-type>0</remote-type>
            <parent-name>[tableau_regional_channel.csv]</parent-name>
            <remote-alias /><aggregation>Count</aggregation><contains-null>true</contains-null>
            <attributes>
              <attribute datatype='string' name='character-set'>&quot;UTF-8&quot;</attribute>
              <attribute datatype='string' name='collation'>&quot;en_US&quot;</attribute>
              <attribute datatype='string' name='field-delimiter'>&quot;,&quot;</attribute>
              <attribute datatype='string' name='header-row'>&quot;true&quot;</attribute>
              <attribute datatype='string' name='locale'>&quot;en_US&quot;</attribute>
            </attributes>
          </metadata-record>
        </metadata-records>
      </connection>
      <aliases enabled='yes' />
      <column caption='Region' datatype='string' name='[region]' role='dimension' type='nominal' />
      <column caption='City' datatype='string' name='[city]' role='dimension' type='nominal' />
      <column caption='Channel' datatype='string' name='[acquisition_channel]' role='dimension' type='nominal' />
      <column caption='Net Revenue ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[net_revenue]' role='measure' type='quantitative' />
      <column caption='Net Profit ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[net_profit]' role='measure' type='quantitative' />
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
      <object-graph>
        <objects>
          <object caption='tableau_regional_channel.csv' id='reg_OBJ1'>
            <properties context=''>
              <relation connection='textscan.reg_conn' name='tableau_regional_channel.csv' table='[tableau_regional_channel#csv]' type='table' />
            </properties>
          </object>
        </objects>
      </object-graph>
    </datasource>

    <!-- 5. Customer RFM Segments -->
    <datasource caption='Customer RFM Segments' inline='true' name='federated.ds_rfm' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='tableau_rfm_segments' name='textscan.rfm_conn'>
            <connection class='textscan' directory='{data_dir}' filename='tableau_rfm_segments.csv' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.rfm_conn' name='tableau_rfm_segments.csv' table='[tableau_rfm_segments#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='string' name='customer_id' ordinal='0' />
            <column datatype='integer' name='recency' ordinal='1' />
            <column datatype='integer' name='frequency' ordinal='2' />
            <column datatype='real' name='monetary' ordinal='3' />
            <column datatype='real' name='net_profit' ordinal='4' />
            <column datatype='integer' name='cluster' ordinal='5' />
            <column datatype='string' name='segment' ordinal='6' />
            <column datatype='string' name='region' ordinal='7' />
            <column datatype='string' name='city' ordinal='8' />
            <column datatype='string' name='acquisition_channel' ordinal='9' />
          </columns>
        </relation>
        <metadata-records>
          <metadata-record class='capability'>
            <remote-name /><remote-type>0</remote-type>
            <parent-name>[tableau_rfm_segments.csv]</parent-name>
            <remote-alias /><aggregation>Count</aggregation><contains-null>true</contains-null>
            <attributes>
              <attribute datatype='string' name='character-set'>&quot;UTF-8&quot;</attribute>
              <attribute datatype='string' name='collation'>&quot;en_US&quot;</attribute>
              <attribute datatype='string' name='field-delimiter'>&quot;,&quot;</attribute>
              <attribute datatype='string' name='header-row'>&quot;true&quot;</attribute>
              <attribute datatype='string' name='locale'>&quot;en_US&quot;</attribute>
            </attributes>
          </metadata-record>
        </metadata-records>
      </connection>
      <aliases enabled='yes' />
      <column caption='Customer ID' datatype='string' name='[customer_id]' role='dimension' type='nominal' />
      <column caption='Segment' datatype='string' name='[segment]' role='dimension' type='nominal' />
      <column caption='Region' datatype='string' name='[region]' role='dimension' type='nominal' />
      <column caption='Channel' datatype='string' name='[acquisition_channel]' role='dimension' type='nominal' />
      <column caption='Recency (Days)' datatype='integer' name='[recency]' role='measure' type='quantitative' />
      <column caption='Frequency (Orders)' datatype='integer' name='[frequency]' role='measure' type='quantitative' />
      <column caption='Monetary ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[monetary]' role='measure' type='quantitative' />
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
      <object-graph>
        <objects>
          <object caption='tableau_rfm_segments.csv' id='rfm_OBJ1'>
            <properties context=''>
              <relation connection='textscan.rfm_conn' name='tableau_rfm_segments.csv' table='[tableau_rfm_segments#csv]' type='table' />
            </properties>
          </object>
        </objects>
      </object-graph>
    </datasource>

    <!-- 6. Monthly ML Forecast -->
    <datasource caption='Monthly Forecast' inline='true' name='federated.ds_forecast' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='tableau_monthly_forecast' name='textscan.forecast_conn'>
            <connection class='textscan' directory='{data_dir}' filename='tableau_monthly_forecast.csv' password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.forecast_conn' name='tableau_monthly_forecast.csv' table='[tableau_monthly_forecast#csv]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            <column datatype='string' name='category' ordinal='0' />
            <column datatype='date' name='year_month' ordinal='1' />
            <column datatype='real' name='net_revenue' ordinal='2' />
            <column datatype='real' name='operating_cost' ordinal='3' />
            <column datatype='integer' name='total_orders' ordinal='4' />
            <column datatype='real' name='avg_discount' ordinal='5' />
            <column datatype='real' name='rev_lag_1' ordinal='6' />
            <column datatype='real' name='cost_lag_1' ordinal='7' />
            <column datatype='real' name='rev_lag_2' ordinal='8' />
            <column datatype='real' name='cost_lag_2' ordinal='9' />
            <column datatype='real' name='rev_lag_3' ordinal='10' />
            <column datatype='real' name='cost_lag_3' ordinal='11' />
            <column datatype='real' name='rev_lag_12' ordinal='12' />
            <column datatype='real' name='cost_lag_12' ordinal='13' />
            <column datatype='real' name='rev_roll_3' ordinal='14' />
            <column datatype='real' name='cost_roll_3' ordinal='15' />
            <column datatype='integer' name='month_num' ordinal='16' />
            <column datatype='real' name='month_sin' ordinal='17' />
            <column datatype='real' name='month_cos' ordinal='18' />
            <column datatype='integer' name='is_peak_q4' ordinal='19' />
            <column datatype='integer' name='time_idx' ordinal='20' />
            <column datatype='real' name='pred_revenue_gbdt' ordinal='21' />
            <column datatype='real' name='pred_cost_gbdt' ordinal='22' />
          </columns>
        </relation>
        <metadata-records>
          <metadata-record class='capability'>
            <remote-name /><remote-type>0</remote-type>
            <parent-name>[tableau_monthly_forecast.csv]</parent-name>
            <remote-alias /><aggregation>Count</aggregation><contains-null>true</contains-null>
            <attributes>
              <attribute datatype='string' name='character-set'>&quot;UTF-8&quot;</attribute>
              <attribute datatype='string' name='collation'>&quot;en_US&quot;</attribute>
              <attribute datatype='string' name='field-delimiter'>&quot;,&quot;</attribute>
              <attribute datatype='string' name='header-row'>&quot;true&quot;</attribute>
              <attribute datatype='string' name='locale'>&quot;en_US&quot;</attribute>
            </attributes>
          </metadata-record>
        </metadata-records>
      </connection>
      <aliases enabled='yes' />
      <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
      <column caption='Month' datatype='date' name='[year_month]' role='dimension' type='ordinal' />
      <column caption='Actual Revenue ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[net_revenue]' role='measure' type='quantitative' />
      <column caption='Predicted Revenue GBDT ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[pred_revenue_gbdt]' role='measure' type='quantitative' />
      <column caption='Actual Cost ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[operating_cost]' role='measure' type='quantitative' />
      <column caption='Predicted Cost GBDT ($)' datatype='real' default-format='c&quot;$&quot;#,##0' name='[pred_cost_gbdt]' role='measure' type='quantitative' />
      <layout dim-ordering='alphabetic' measure-ordering='alphabetic' show-structure='true' />
      <object-graph>
        <objects>
          <object caption='tableau_monthly_forecast.csv' id='forecast_OBJ1'>
            <properties context=''>
              <relation connection='textscan.forecast_conn' name='tableau_monthly_forecast.csv' table='[tableau_monthly_forecast#csv]' type='table' />
            </properties>
          </object>
        </objects>
      </object-graph>
    </datasource>
  </datasources>

  <worksheets>
    <!-- KPI 1: Net Revenue -->
    <worksheet name='KPI Net Revenue'>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Net Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Automatic' />
            <encodings><text column='[federated.ds_profit].[sum:net_revenue:qk]' /></encodings>
            <customized-label>
              <formatted-text>
                <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='22'><![CDATA[<[federated.ds_profit].[sum:net_revenue:qk]>]]></run>
                <run>Æ&#10;</run>
                <run fontcolor='#6C757D' fontname='Segoe UI' fontsize='9'>TOTAL NET REVENUE (2023–2025)</run>
              </formatted-text>
            </customized-label>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-alignment' value='center' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows /><cols />
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- KPI 2: Net Profit -->
    <worksheet name='KPI Net Profit'>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Net Profit ($)' datatype='real' name='[net_profit]' role='measure' type='quantitative' />
            <column-instance column='[net_profit]' derivation='Sum' name='[sum:net_profit:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Automatic' />
            <encodings><text column='[federated.ds_profit].[sum:net_profit:qk]' /></encodings>
            <customized-label>
              <formatted-text>
                <run bold='true' fontcolor='#2A9D8F' fontname='Segoe UI' fontsize='22'><![CDATA[<[federated.ds_profit].[sum:net_profit:qk]>]]></run>
                <run>Æ&#10;</run>
                <run fontcolor='#6C757D' fontname='Segoe UI' fontsize='9'>TOTAL NET PROFIT</run>
              </formatted-text>
            </customized-label>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-alignment' value='center' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows /><cols />
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- KPI 3: Blended Margin -->
    <worksheet name='KPI Blended Margin'>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Net Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column caption='Net Profit ($)' datatype='real' name='[net_profit]' role='measure' type='quantitative' />
            <column caption='Weighted Net Margin (%)' datatype='real' name='[Calc_Weighted_Margin]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([net_profit]) / SUM([net_revenue])' />
            </column>
            <column-instance column='[Calc_Weighted_Margin]' derivation='User' name='[usr:Calc_Weighted_Margin:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Automatic' />
            <encodings><text column='[federated.ds_profit].[usr:Calc_Weighted_Margin:qk]' /></encodings>
            <customized-label>
              <formatted-text>
                <run bold='true' fontcolor='#2A9D8F' fontname='Segoe UI' fontsize='22'><![CDATA[<[federated.ds_profit].[usr:Calc_Weighted_Margin:qk]>]]></run>
                <run>Æ&#10;</run>
                <run fontcolor='#6C757D' fontname='Segoe UI' fontsize='9'>BLENDED NET MARGIN %</run>
              </formatted-text>
            </customized-label>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-alignment' value='center' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows /><cols />
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- KPI 4: Total Orders -->
    <worksheet name='KPI Total Orders'>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Orders' datatype='integer' name='[total_orders]' role='measure' type='quantitative' />
            <column-instance column='[total_orders]' derivation='Sum' name='[sum:total_orders:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Automatic' />
            <encodings><text column='[federated.ds_profit].[sum:total_orders:qk]' /></encodings>
            <customized-label>
              <formatted-text>
                <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='22'><![CDATA[<[federated.ds_profit].[sum:total_orders:qk]>]]></run>
                <run>Æ&#10;</run>
                <run fontcolor='#6C757D' fontname='Segoe UI' fontsize='9'>COMPLETED ORDERS (36 MONTHS)</run>
              </formatted-text>
            </customized-label>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-alignment' value='center' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows /><cols />
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 1: YoY Revenue & Growth -->
    <worksheet name='YoY Revenue Growth'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>Annual Growth Trajectory (+16.5% in 2024 -&gt; +20.6% in 2025)</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='YoY Executive Growth' name='federated.ds_yoy' /></datasources>
          <datasource-dependencies datasource='federated.ds_yoy'>
            <column caption='Year' datatype='integer' name='[order_year]' role='dimension' type='ordinal' />
            <column caption='Annual Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column caption='YoY Growth (%)' datatype='real' name='[yoy_revenue_growth_pct]' role='measure' type='quantitative' />
            <column caption='AOV ($)' datatype='real' name='[aov]' role='measure' type='quantitative' />
            <column-instance column='[order_year]' derivation='None' name='[none:order_year:ok]' pivot='key' type='ordinal' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
            <column-instance column='[yoy_revenue_growth_pct]' derivation='Avg' name='[avg:yoy_revenue_growth_pct:qk]' pivot='key' type='quantitative' />
            <column-instance column='[aov]' derivation='Avg' name='[avg:aov:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <encodings>
              <text column='[federated.ds_yoy].[sum:net_revenue:qk]' />
              <tooltip column='[federated.ds_yoy].[avg:yoy_revenue_growth_pct:qk]' />
              <tooltip column='[federated.ds_yoy].[avg:aov:qk]' />
            </encodings>
            <style>
              <style-rule element='mark'>
                <format attr='mark-color' value='#1B365D' />
                <format attr='mark-labels-show' value='true' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows>[federated.ds_yoy].[sum:net_revenue:qk]</rows>
        <cols>[federated.ds_yoy].[none:order_year:ok]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 2: Category Net Revenue & Margin -->
    <worksheet name='Category Revenue vs Margin'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>Electronics Leads Revenue (46.8%) Yet Trails in Margin (21.8%)</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
            <column caption='Net Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column caption='Net Profit ($)' datatype='real' name='[net_profit]' role='measure' type='quantitative' />
            <column caption='Weighted Net Margin (%)' datatype='real' name='[Calc_Weighted_Margin]' role='measure' type='quantitative'>
              <calculation class='tableau' formula='SUM([net_profit]) / SUM([net_revenue])' />
            </column>
            <column-instance column='[category]' derivation='None' name='[none:category:nk]' pivot='key' type='nominal' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
            <column-instance column='[net_profit]' derivation='Sum' name='[sum:net_profit:qk]' pivot='key' type='quantitative' />
            <column-instance column='[Calc_Weighted_Margin]' derivation='User' name='[usr:Calc_Weighted_Margin:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <encodings>
              <color column='[federated.ds_profit].[usr:Calc_Weighted_Margin:qk]' />
              <text column='[federated.ds_profit].[sum:net_revenue:qk]' />
              <tooltip column='[federated.ds_profit].[sum:net_profit:qk]' />
              <tooltip column='[federated.ds_profit].[usr:Calc_Weighted_Margin:qk]' />
            </encodings>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-labels-cull' value='true' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows>[federated.ds_profit].[none:category:nk]</rows>
        <cols>[federated.ds_profit].[sum:net_revenue:qk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 3: Monthly Revenue Trajectory -->
    <worksheet name='Monthly Revenue Trajectory'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>36-Month Revenue Seasonality (Recurring Q4 Holiday Peaks)</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Year-Month' datatype='string' name='[year_month]' role='dimension' type='nominal' />
            <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
            <column caption='Net Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column-instance column='[year_month]' derivation='None' name='[none:year_month:nk]' pivot='key' type='nominal' />
            <column-instance column='[category]' derivation='None' name='[none:category:nk]' pivot='key' type='nominal' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Line' />
            <encodings><color column='[federated.ds_profit].[none:category:nk]' /></encodings>
          </pane>
        </panes>
        <rows>[federated.ds_profit].[sum:net_revenue:qk]</rows>
        <cols>[federated.ds_profit].[none:year_month:nk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 4: Product Portfolio Quadrant (125 SKUs) -->
    <worksheet name='SKU Portfolio Quadrant'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>125-SKU Margin Matrix: 25 High-Volume Electronics SKUs Flagged as Margin Alerts</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Product Portfolio Matrix' name='federated.ds_portfolio' /></datasources>
          <datasource-dependencies datasource='federated.ds_portfolio'>
            <column caption='SKU' datatype='string' name='[product_name]' role='dimension' type='nominal' />
            <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
            <column caption='Portfolio Quadrant' datatype='string' name='[portfolio_quadrant]' role='dimension' type='nominal' />
            <column caption='Net Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column caption='Net Margin (%)' datatype='real' name='[net_margin_pct]' role='measure' type='quantitative' />
            <column caption='Units Sold' datatype='integer' name='[units_sold]' role='measure' type='quantitative' />
            <column-instance column='[product_name]' derivation='None' name='[none:product_name:nk]' pivot='key' type='nominal' />
            <column-instance column='[category]' derivation='None' name='[none:category:nk]' pivot='key' type='nominal' />
            <column-instance column='[portfolio_quadrant]' derivation='None' name='[none:portfolio_quadrant:nk]' pivot='key' type='nominal' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
            <column-instance column='[net_margin_pct]' derivation='Avg' name='[avg:net_margin_pct:qk]' pivot='key' type='quantitative' />
            <column-instance column='[units_sold]' derivation='Sum' name='[sum:units_sold:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Circle' />
            <encodings>
              <color column='[federated.ds_portfolio].[none:portfolio_quadrant:nk]' />
              <size column='[federated.ds_portfolio].[sum:units_sold:qk]' />
              <lod column='[federated.ds_portfolio].[none:product_name:nk]' />
              <tooltip column='[federated.ds_portfolio].[none:category:nk]' />
            </encodings>
          </pane>
        </panes>
        <rows>[federated.ds_portfolio].[avg:net_margin_pct:qk]</rows>
        <cols>[federated.ds_portfolio].[sum:net_revenue:qk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 5: Category Cost Decomposition -->
    <worksheet name='Category Cost Structure'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>Cost Structure: COGS vs. Shipping vs. Net Profit</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Category Profitability' name='federated.ds_profit' /></datasources>
          <datasource-dependencies datasource='federated.ds_profit'>
            <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
            <column caption='COGS ($)' datatype='real' name='[cogs]' role='measure' type='quantitative' />
            <column caption='Shipping Cost ($)' datatype='real' name='[shipping_cost]' role='measure' type='quantitative' />
            <column caption='Net Profit ($)' datatype='real' name='[net_profit]' role='measure' type='quantitative' />
            <column-instance column='[category]' derivation='None' name='[none:category:nk]' pivot='key' type='nominal' />
            <column-instance column='[cogs]' derivation='Sum' name='[sum:cogs:qk]' pivot='key' type='quantitative' />
            <column-instance column='[shipping_cost]' derivation='Sum' name='[sum:shipping_cost:qk]' pivot='key' type='quantitative' />
            <column-instance column='[net_profit]' derivation='Sum' name='[sum:net_profit:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
          </pane>
          <pane id='1' selection-relaxation-option='selection-relaxation-allow' y-axis-name='[federated.ds_profit].[sum:net_profit:qk]'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <style><style-rule element='mark'><format attr='mark-color' value='#2A9D8F' /></style-rule></style>
          </pane>
          <pane id='2' selection-relaxation-option='selection-relaxation-allow' y-axis-name='[federated.ds_profit].[sum:cogs:qk]'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <style><style-rule element='mark'><format attr='mark-color' value='#6C757D' /></style-rule></style>
          </pane>
        </panes>
        <rows>([federated.ds_profit].[sum:net_profit:qk] + [federated.ds_profit].[sum:cogs:qk])</rows>
        <cols>[federated.ds_profit].[none:category:nk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 6: Regional & Channel Profitability -->
    <worksheet name='Regional &amp; Channel Matrix'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>South Region ($4.58M) &amp; Organic Search ($3.59M) Drive Core Profit</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Regional &amp; Channel' name='federated.ds_region' /></datasources>
          <datasource-dependencies datasource='federated.ds_region'>
            <column caption='Region' datatype='string' name='[region]' role='dimension' type='nominal' />
            <column caption='Channel' datatype='string' name='[acquisition_channel]' role='dimension' type='nominal' />
            <column caption='Net Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column caption='Net Profit ($)' datatype='real' name='[net_profit]' role='measure' type='quantitative' />
            <column-instance column='[region]' derivation='None' name='[none:region:nk]' pivot='key' type='nominal' />
            <column-instance column='[acquisition_channel]' derivation='None' name='[none:acquisition_channel:nk]' pivot='key' type='nominal' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
            <column-instance column='[net_profit]' derivation='Sum' name='[sum:net_profit:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <encodings>
              <color column='[federated.ds_region].[none:acquisition_channel:nk]' />
              <tooltip column='[federated.ds_region].[sum:net_profit:qk]' />
            </encodings>
          </pane>
        </panes>
        <rows>[federated.ds_region].[none:region:nk]</rows>
        <cols>[federated.ds_region].[sum:net_revenue:qk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 7: RFM Segment Revenue Share -->
    <worksheet name='Segment Revenue Share'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>Pareto Impact: Champions (15.7% Users) Generate 57.4% of Revenue</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Customer RFM Segments' name='federated.ds_rfm' /></datasources>
          <datasource-dependencies datasource='federated.ds_rfm'>
            <column caption='Segment' datatype='string' name='[segment]' role='dimension' type='nominal' />
            <column caption='Monetary ($)' datatype='real' name='[monetary]' role='measure' type='quantitative' />
            <column caption='Customer ID' datatype='string' name='[customer_id]' role='dimension' type='nominal' />
            <column-instance column='[segment]' derivation='None' name='[none:segment:nk]' pivot='key' type='nominal' />
            <column-instance column='[monetary]' derivation='Sum' name='[sum:monetary:qk]' pivot='key' type='quantitative' />
            <column-instance column='[customer_id]' derivation='CountD' name='[ctd:customer_id:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <encodings>
              <color column='[federated.ds_rfm].[none:segment:nk]' />
              <text column='[federated.ds_rfm].[sum:monetary:qk]' />
              <tooltip column='[federated.ds_rfm].[ctd:customer_id:qk]' />
            </encodings>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-labels-cull' value='true' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows>[federated.ds_rfm].[none:segment:nk]</rows>
        <cols>[federated.ds_rfm].[sum:monetary:qk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 8: RFM Segment Customer Count -->
    <worksheet name='Segment Customer Count'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#E76F51' fontname='Segoe UI' fontsize='11'>Retention Alert: 885 At-Risk Regulars (30.0%) Need Win-Back</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Customer RFM Segments' name='federated.ds_rfm' /></datasources>
          <datasource-dependencies datasource='federated.ds_rfm'>
            <column caption='Segment' datatype='string' name='[segment]' role='dimension' type='nominal' />
            <column caption='Customer ID' datatype='string' name='[customer_id]' role='dimension' type='nominal' />
            <column caption='Recency (Days)' datatype='integer' name='[recency]' role='measure' type='quantitative' />
            <column-instance column='[segment]' derivation='None' name='[none:segment:nk]' pivot='key' type='nominal' />
            <column-instance column='[customer_id]' derivation='CountD' name='[ctd:customer_id:qk]' pivot='key' type='quantitative' />
            <column-instance column='[recency]' derivation='Avg' name='[avg:recency:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Bar' />
            <encodings>
              <color column='[federated.ds_rfm].[none:segment:nk]' />
              <text column='[federated.ds_rfm].[ctd:customer_id:qk]' />
              <tooltip column='[federated.ds_rfm].[avg:recency:qk]' />
            </encodings>
            <style>
              <style-rule element='mark'>
                <format attr='mark-labels-show' value='true' />
                <format attr='mark-labels-cull' value='true' />
              </style-rule>
            </style>
          </pane>
        </panes>
        <rows>[federated.ds_rfm].[none:segment:nk]</rows>
        <cols>[federated.ds_rfm].[ctd:customer_id:qk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 9: RFM Behavioral Scatter -->
    <worksheet name='RFM Customer Scatter'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>Customer Lifecycle Map: Recency vs. Monetary Value (Sized by Frequency)</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Customer RFM Segments' name='federated.ds_rfm' /></datasources>
          <datasource-dependencies datasource='federated.ds_rfm'>
            <column caption='Customer ID' datatype='string' name='[customer_id]' role='dimension' type='nominal' />
            <column caption='Segment' datatype='string' name='[segment]' role='dimension' type='nominal' />
            <column caption='Recency (Days)' datatype='integer' name='[recency]' role='measure' type='quantitative' />
            <column caption='Monetary ($)' datatype='real' name='[monetary]' role='measure' type='quantitative' />
            <column caption='Frequency (Orders)' datatype='integer' name='[frequency]' role='measure' type='quantitative' />
            <column-instance column='[customer_id]' derivation='None' name='[none:customer_id:nk]' pivot='key' type='nominal' />
            <column-instance column='[segment]' derivation='None' name='[none:segment:nk]' pivot='key' type='nominal' />
            <column-instance column='[recency]' derivation='Avg' name='[avg:recency:qk]' pivot='key' type='quantitative' />
            <column-instance column='[monetary]' derivation='Avg' name='[avg:monetary:qk]' pivot='key' type='quantitative' />
            <column-instance column='[frequency]' derivation='Avg' name='[avg:frequency:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='Circle' />
            <encodings>
              <color column='[federated.ds_rfm].[none:segment:nk]' />
              <size column='[federated.ds_rfm].[avg:frequency:qk]' />
              <lod column='[federated.ds_rfm].[none:customer_id:nk]' />
            </encodings>
          </pane>
        </panes>
        <rows>[federated.ds_rfm].[avg:monetary:qk]</rows>
        <cols>[federated.ds_rfm].[avg:recency:qk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 10: Forecast Actual vs Predicted Revenue -->
    <worksheet name='Actual vs Predicted Revenue'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='11'>Holdout Revenue Forecast: Actual vs. GBDT (R2 = 0.931, MAPE = 10.5%)</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Monthly Forecast' name='federated.ds_forecast' /></datasources>
          <datasource-dependencies datasource='federated.ds_forecast'>
            <column caption='Month' datatype='date' name='[year_month]' role='dimension' type='ordinal' />
            <column caption='Actual Revenue ($)' datatype='real' name='[net_revenue]' role='measure' type='quantitative' />
            <column caption='Predicted Revenue GBDT ($)' datatype='real' name='[pred_revenue_gbdt]' role='measure' type='quantitative' />
            <column-instance column='[year_month]' derivation='Month-Trunc' name='[tmn:year_month:ok]' pivot='key' type='ordinal' />
            <column-instance column='[net_revenue]' derivation='Sum' name='[sum:net_revenue:qk]' pivot='key' type='quantitative' />
            <column-instance column='[pred_revenue_gbdt]' derivation='Sum' name='[sum:pred_revenue_gbdt:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'><view><breakdown value='auto' /></view><mark class='Line' /></pane>
          <pane id='1' selection-relaxation-option='selection-relaxation-allow' y-axis-name='[federated.ds_forecast].[sum:net_revenue:qk]'>
            <view><breakdown value='auto' /></view><mark class='Line' />
            <style><style-rule element='mark'><format attr='mark-color' value='#1B365D' /></style-rule></style>
          </pane>
          <pane id='2' selection-relaxation-option='selection-relaxation-allow' y-axis-name='[federated.ds_forecast].[sum:pred_revenue_gbdt:qk]'>
            <view><breakdown value='auto' /></view><mark class='Line' />
            <style><style-rule element='mark'><format attr='mark-color' value='#E67E22' /></style-rule></style>
          </pane>
        </panes>
        <rows>([federated.ds_forecast].[sum:net_revenue:qk] + [federated.ds_forecast].[sum:pred_revenue_gbdt:qk])</rows>
        <cols>[federated.ds_forecast].[tmn:year_month:ok]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>

    <!-- Chart 11: Forecast Actual vs Predicted Cost -->
    <worksheet name='Actual vs Predicted Cost'>
      <layout-options>
        <title>
          <formatted-text>
            <run bold='true' fontcolor='#E76F51' fontname='Segoe UI' fontsize='11'>Operating Cost Forecast by Category (R2 = 0.941, MAPE = 10.9%)</run>
          </formatted-text>
        </title>
      </layout-options>
      <table>
        <view>
          <datasources><datasource caption='Monthly Forecast' name='federated.ds_forecast' /></datasources>
          <datasource-dependencies datasource='federated.ds_forecast'>
            <column caption='Category' datatype='string' name='[category]' role='dimension' type='nominal' />
            <column caption='Actual Cost ($)' datatype='real' name='[operating_cost]' role='measure' type='quantitative' />
            <column caption='Predicted Cost GBDT ($)' datatype='real' name='[pred_cost_gbdt]' role='measure' type='quantitative' />
            <column-instance column='[category]' derivation='None' name='[none:category:nk]' pivot='key' type='nominal' />
            <column-instance column='[operating_cost]' derivation='Sum' name='[sum:operating_cost:qk]' pivot='key' type='quantitative' />
            <column-instance column='[pred_cost_gbdt]' derivation='Sum' name='[sum:pred_cost_gbdt:qk]' pivot='key' type='quantitative' />
          </datasource-dependencies>
          <aggregation value='true' />
        </view>
        <style />
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'><view><breakdown value='auto' /></view><mark class='Bar' /></pane>
          <pane id='1' selection-relaxation-option='selection-relaxation-allow' y-axis-name='[federated.ds_forecast].[sum:operating_cost:qk]'>
            <view><breakdown value='auto' /></view><mark class='Bar' />
            <style><style-rule element='mark'><format attr='mark-color' value='#6C757D' /></style-rule></style>
          </pane>
          <pane id='2' selection-relaxation-option='selection-relaxation-allow' y-axis-name='[federated.ds_forecast].[sum:pred_cost_gbdt:qk]'>
            <view><breakdown value='auto' /></view><mark class='Bar' />
            <style><style-rule element='mark'><format attr='mark-color' value='#E76F51' /></style-rule></style>
          </pane>
        </panes>
        <rows>([federated.ds_forecast].[sum:operating_cost:qk] + [federated.ds_forecast].[sum:pred_cost_gbdt:qk])</rows>
        <cols>[federated.ds_forecast].[none:category:nk]</cols>
      </table>
      <simple-id uuid='{uid()}' />
    </worksheet>
  </worksheets>

  <dashboards>
    <!-- DASHBOARD 1: Executive Story & KPIs -->
    <dashboard enable-sort-zone-taborder='true' name='1. Executive Story &amp; KPIs'>
      <style><style-rule element='table'><format attr='background-color' value='#F4F6F9' /></style-rule></style>
      <size maxheight='880' maxwidth='1400' minheight='880' minwidth='1400' sizing-mode='fixed' />
      <zones>
        <zone h='100000' id='100' type-v2='layout-basic' w='100000' x='0' y='0'>
          <zone h='98000' id='101' param='vert' type-v2='layout-flow' w='98000' x='1000' y='1000'>
            <zone forceUpdate='true' h='10500' id='102' type-v2='text' w='98000' x='1000' y='1000'>
              <formatted-text>
                <run bold='true' fontcolor='#FFFFFF' fontname='Segoe UI' fontsize='17'>RETAIL ANALYTICS STORY: GROWTH, MARGINS &amp; SEASONAL MOMENTUM</run>
                <run>Æ&#10;</run>
                <run fontcolor='#D6E4F0' fontname='Segoe UI' fontsize='10'>Key Takeaway: Revenue accelerated +16.5% (2024) to +20.6% (2025) with Q4 holiday surges, while high-margin Personal Care (50.9%) and Home &amp; Living (42.8%) outperform Electronics (21.8%).</run>
              </formatted-text>
              {banner_style()}
            </zone>
            <zone h='14000' id='103' param='horz' type-v2='layout-flow' w='98000' x='1000' y='11500'>
              <zone h='14000' id='104' name='KPI Net Revenue' show-title='false' w='24500' x='1000' y='11500'>{card_style()}</zone>
              <zone h='14000' id='105' name='KPI Net Profit' show-title='false' w='24500' x='25500' y='11500'>{card_style()}</zone>
              <zone h='14000' id='106' name='KPI Blended Margin' show-title='false' w='24500' x='50000' y='11500'>{card_style()}</zone>
              <zone h='14000' id='107' name='KPI Total Orders' show-title='false' w='24500' x='74500' y='11500'>{card_style()}</zone>
            </zone>
            <zone h='36500' id='108' param='horz' type-v2='layout-flow' w='98000' x='1000' y='25500'>
              <zone h='36500' id='109' name='Category Revenue vs Margin' w='56000' x='1000' y='25500'>{card_style()}</zone>
              <zone h='36500' id='110' name='YoY Revenue Growth' w='42000' x='57000' y='25500'>{card_style()}</zone>
            </zone>
            <zone h='37000' id='111' name='Monthly Revenue Trajectory' w='98000' x='1000' y='62000'>{card_style()}</zone>
          </zone>
        </zone>
      </zones>
      <devicelayouts><devicelayout auto-generated='true' name='Phone' /></devicelayouts>
      <simple-id uuid='{uid()}' />
    </dashboard>

    <!-- DASHBOARD 2: SKU Margin Matrix & Regional Performance -->
    <dashboard enable-sort-zone-taborder='true' name='2. SKU &amp; Regional Matrix'>
      <style><style-rule element='table'><format attr='background-color' value='#F4F6F9' /></style-rule></style>
      <size maxheight='880' maxwidth='1400' minheight='880' minwidth='1400' sizing-mode='fixed' />
      <zones>
        <zone h='100000' id='200' type-v2='layout-basic' w='100000' x='0' y='0'>
          <zone h='98000' id='201' param='vert' type-v2='layout-flow' w='98000' x='1000' y='1000'>
            <zone forceUpdate='true' h='10500' id='202' type-v2='text' w='98000' x='1000' y='1000'>
              <formatted-text>
                <run bold='true' fontcolor='#FFFFFF' fontname='Segoe UI' fontsize='17'>THE MARGIN PARADOX: 125-SKU PORTFOLIO &amp; REGIONAL PROFITABILITY</run>
                <run>Æ&#10;</run>
                <run fontcolor='#D6E4F0' fontname='Segoe UI' fontsize='10'>Story Insight: 25 high-volume Electronics SKUs sit in the Margin Alert quadrant (22% net margin), while 64 Cash Gem SKUs in Personal Care &amp; Home offer 43–51% margins for bundle upsells.</run>
              </formatted-text>
              {banner_style()}
            </zone>
            <zone h='46000' id='203' param='horz' type-v2='layout-flow' w='98000' x='1000' y='11500'>
              <zone h='46000' id='204' name='SKU Portfolio Quadrant' w='58000' x='1000' y='11500'>{card_style()}</zone>
              <zone h='46000' id='205' name='Category Cost Structure' w='40000' x='59000' y='11500'>{card_style()}</zone>
            </zone>
            <zone h='41500' id='206' name='Regional &amp; Channel Matrix' w='98000' x='1000' y='57500'>{card_style()}</zone>
          </zone>
        </zone>
      </zones>
      <devicelayouts><devicelayout auto-generated='true' name='Phone' /></devicelayouts>
      <simple-id uuid='{uid()}' />
    </dashboard>

    <!-- DASHBOARD 3: Customer RFM & Retention -->
    <dashboard enable-sort-zone-taborder='true' name='3. Customer RFM &amp; Retention'>
      <style><style-rule element='table'><format attr='background-color' value='#F4F6F9' /></style-rule></style>
      <size maxheight='880' maxwidth='1400' minheight='880' minwidth='1400' sizing-mode='fixed' />
      <zones>
        <zone h='100000' id='300' type-v2='layout-basic' w='100000' x='0' y='0'>
          <zone h='98000' id='301' param='vert' type-v2='layout-flow' w='98000' x='1000' y='1000'>
            <zone forceUpdate='true' h='10500' id='302' type-v2='text' w='98000' x='1000' y='1000'>
              <formatted-text>
                <run bold='true' fontcolor='#FFFFFF' fontname='Segoe UI' fontsize='17'>CUSTOMER SEGMENTATION (RFM + K-MEANS, SILHOUETTE = 0.47)</run>
                <run>Æ&#10;</run>
                <run fontcolor='#D6E4F0' fontname='Segoe UI' fontsize='10'>Story Insight: Top 15.7% Champions (463 buyers) contribute 57.4% of revenue ($12.7K avg spend), while 885 At-Risk Regulars (15.9% revenue) averaged 231 days since last order.</run>
              </formatted-text>
              {banner_style()}
            </zone>
            <zone h='42000' id='303' param='horz' type-v2='layout-flow' w='98000' x='1000' y='11500'>
              <zone h='42000' id='304' name='Segment Revenue Share' w='49000' x='1000' y='11500'>{card_style()}</zone>
              <zone h='42000' id='305' name='Segment Customer Count' w='49000' x='50000' y='11500'>{card_style()}</zone>
            </zone>
            <zone h='45500' id='306' name='RFM Customer Scatter' w='98000' x='1000' y='53500'>{card_style()}</zone>
          </zone>
        </zone>
      </zones>
      <devicelayouts><devicelayout auto-generated='true' name='Phone' /></devicelayouts>
      <simple-id uuid='{uid()}' />
    </dashboard>

    <!-- DASHBOARD 4: ML Forecast & Executive Action Plan -->
    <dashboard enable-sort-zone-taborder='true' name='4. ML Forecast &amp; Actions'>
      <style><style-rule element='table'><format attr='background-color' value='#F4F6F9' /></style-rule></style>
      <size maxheight='880' maxwidth='1400' minheight='880' minwidth='1400' sizing-mode='fixed' />
      <zones>
        <zone h='100000' id='400' type-v2='layout-basic' w='100000' x='0' y='0'>
          <zone h='98000' id='401' param='vert' type-v2='layout-flow' w='98000' x='1000' y='1000'>
            <zone forceUpdate='true' h='10500' id='402' type-v2='text' w='98000' x='1000' y='1000'>
              <formatted-text>
                <run bold='true' fontcolor='#FFFFFF' fontname='Segoe UI' fontsize='17'>ML REVENUE &amp; COST FORECASTING + STRATEGIC ACTION PLAN</run>
                <run>Æ&#10;</run>
                <run fontcolor='#D6E4F0' fontname='Segoe UI' fontsize='10'>Model Benchmark: Linear Trend (MAPE 8.4%, R2 0.97) and Gradient Boosting (MAPE 10.5%, R2 0.93) cut forecasting error by 40–52% vs. 3-month moving average (17.4%).</run>
              </formatted-text>
              {banner_style()}
            </zone>
            <zone h='56000' id='403' param='horz' type-v2='layout-flow' w='98000' x='1000' y='11500'>
              <zone h='56000' id='404' name='Actual vs Predicted Revenue' w='52000' x='1000' y='11500'>{card_style()}</zone>
              <zone h='56000' id='405' name='Actual vs Predicted Cost' w='46000' x='53000' y='11500'>{card_style()}</zone>
            </zone>
            <zone forceUpdate='true' h='31500' id='406' type-v2='text' w='98000' x='1000' y='67500'>
              <formatted-text>
                <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='13'>RECOMMENDED BUSINESS ACTIONS</run>
                <run>Æ&#10;</run>
                <run bold='true' fontcolor='#2A9D8F' fontname='Segoe UI' fontsize='10'>1. Merchandising &amp; Margin Mix: </run>
                <run fontcolor='#222222' fontname='Segoe UI' fontsize='10'>Bundle high-volume Electronics traffic drivers with high-margin Personal Care (50.9%) and Home &amp; Living (42.8%) Cash Gems to lift blended net margin from 32.6% toward 36%+.</run>
                <run>Æ&#10;</run>
                <run bold='true' fontcolor='#E76F51' fontname='Segoe UI' fontsize='10'>2. CRM &amp; Churn Prevention: </run>
                <run fontcolor='#222222' fontname='Segoe UI' fontsize='10'>Launch automated day-45/day-60 win-back triggers for the 885 At-Risk Regulars ($1.64M historical value), while redirecting paid retargeting budget away from Low-Value one-time buyers (2.4% revenue).</run>
                <run>Æ&#10;</run>
                <run bold='true' fontcolor='#1B365D' fontname='Segoe UI' fontsize='10'>3. Inventory &amp; Cost Planning: </run>
                <run fontcolor='#222222' fontname='Segoe UI' fontsize='10'>Use ML category forecasts (R2 = 0.93–0.97) to pre-allocate Q4 safety stock and negotiate Electronics shipping tiers ahead of November–December demand spikes.</run>
              </formatted-text>
              {card_style("#1B365D", "#FFFFFF", "12", "5")}
            </zone>
          </zone>
        </zone>
      </zones>
      <devicelayouts><devicelayout auto-generated='true' name='Phone' /></devicelayouts>
      <simple-id uuid='{uid()}' />
    </dashboard>
  </dashboards>

  <windows>
    <window class='dashboard' maximized='true' name='1. Executive Story &amp; KPIs'>
      <viewpoints>
        <viewpoint name='KPI Net Revenue' />
        <viewpoint name='KPI Net Profit' />
        <viewpoint name='KPI Blended Margin' />
        <viewpoint name='KPI Total Orders' />
        <viewpoint name='Category Revenue vs Margin'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='YoY Revenue Growth'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='Monthly Revenue Trajectory'><zoom type='entire-view' /></viewpoint>
      </viewpoints>
      <active id='-1' />
      <simple-id uuid='{uid()}' />
    </window>
    <window class='dashboard' name='2. SKU &amp; Regional Matrix'>
      <viewpoints>
        <viewpoint name='SKU Portfolio Quadrant'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='Category Cost Structure'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='Regional &amp; Channel Matrix'><zoom type='entire-view' /></viewpoint>
      </viewpoints>
      <active id='-1' />
      <simple-id uuid='{uid()}' />
    </window>
    <window class='dashboard' name='3. Customer RFM &amp; Retention'>
      <viewpoints>
        <viewpoint name='Segment Revenue Share'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='Segment Customer Count'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='RFM Customer Scatter'><zoom type='entire-view' /></viewpoint>
      </viewpoints>
      <active id='-1' />
      <simple-id uuid='{uid()}' />
    </window>
    <window class='dashboard' name='4. ML Forecast &amp; Actions'>
      <viewpoints>
        <viewpoint name='Actual vs Predicted Revenue'><zoom type='entire-view' /></viewpoint>
        <viewpoint name='Actual vs Predicted Cost'><zoom type='entire-view' /></viewpoint>
      </viewpoints>
      <active id='-1' />
      <simple-id uuid='{uid()}' />
    </window>
  </windows>
</workbook>
"""
    ET.fromstring(xml)
    with open(twb_path, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"Generated 4-dashboard Storytelling Tableau workbook: {twb_path} ({os.path.getsize(twb_path):,} bytes)")
    return twb_path


if __name__ == "__main__":
    build_twb(r"d:\DUE\Logistics\retail-analytics-forecasting-gcp")
