/******************************************************************************************************/
/** Spectrum Plot:
 *  A simple D3.js based scatter plot with update functionality
 */


/**
 * Class constructor
 * Creates and returns a new scatter plot (with D3.js)
 *
 * @param {String}: plotContainer the name of the plot container (typically a div element id)
 * @param {String}: plotName the name of the new plot (for the id attribute)
 * @param {Integer}: plotIndex the index of the plot to generate (used for plot row generation)
 *
 * @returns {jqPlot}: the resulting plot
 * TODO: create an event handling mechanism for the actual point markers in the plot
 * (the plot should receive and change the position of the markers)
 */
function seSpectrumPlot(plotContainer,plotName,plotIndex){
    this.data = [[0.0,0.0],[1.0,0.0]];
    var _this = this;

    var margin = {top: 20, right: 30, bottom: 30, left: 60},
    width = 650 - margin.left - margin.right,
    height = 320 - margin.top - margin.bottom;
    this.width= width;
    this.height= height;

    var bisectMass = d3.bisector(function(d) { return d[0]; }).left;
    var x = d3.scale.linear()
        .range([0, width]);
    this.x = x;

    var y = d3.scale.linear()
        .range([height, 0]);
    this.y = y;


    this.xAxis = d3.svg.axis()
        .scale(this.x)
        .orient("bottom")
        .ticks(5)
        .tickFormat(d3.format("5.4g"));

    //this.xAxis.call(this.x);

    this.yAxis = d3.svg.axis()
        .scale(this.y)
        .orient("left")
        .ticks(8)
        .tickFormat(d3.format("4.2g"));

    //add a plot row for every second slider
    //if (plotIndex  % 2 == 0){
    //d3.select(plotContainer).append("div")
    //    .attr("class","spectrum-plot-row");
    //}


    //select last plot row:
    var plotContainer =  d3.select(plotContainer); //= d3.select( d3.selectAll(".spectrum-plot-row")[0].pop() );
    var plotSubContainer = plotContainer.append("div")
        .attr("id","plotSubContainer_"+plotName)
        .attr("class","spectrum-plot-sub-container spectrum-plot-"+plotIndex);
        //.style("height","400px")
        //.style("width","400px");

    this.svg = plotSubContainer.append("svg")
        .attr("width", width + margin.left + margin.right)
        .attr("height", height + margin.top + margin.bottom)
        .append("g")
        .attr("transform", "translate(" + margin.left + "," + margin.top + ")");


    this.svg.append("g")
          .attr("class", "x axis")
          .attr("transform", "translate(0," + height + ")")
          .call(this.xAxis)
        .append("text")
          .attr("class", "label")
          .attr("x", width)
          .attr("y", -6)
          .style("text-anchor", "end")
          .text("m/z");
    //console.log(this.svg);

    this.svg.append("g")
        .attr("class", "y axis")
        .call(this.yAxis)
      .append("text")
        .attr("class", "label")
        .attr("transform", "rotate(-90)")
        .attr("y", 6)
        .attr("dy", ".71em")
        .style("text-anchor", "end")
        .text("intensity");

    //add a line to the plot:
    this.line = this.svg.append('path')
        .attr('class', 'spectrum-plot-data-line');
    this.draw();

    //prepare data overlay:
    var focus = this.svg.append("g")
        .attr("class", "focus")
        .style("display", "none");

    focus.append("text")
        .attr("x", 50)
        .attr("dy", ".35em");


    var overlay = d3.svg.area()
        .x(function (d) { return x(d[0]); })
        .y0(0)
        .y1(height);

    this.svg.append('path')
        .attr('class', 'spectrum-plot-overlay')
        .attr('d', overlay(this.data))
        .on("mouseover", function() { focus.style("display", null); })
        .on("mouseout", function() { focus.style("display", "none"); })
        .on("mousemove", mousemove);

	function mousemove() {
        var x0 = x.invert(d3.mouse(this)[0]).toPrecision(6);
        focus.select("text").text("m/z: " + x0);
	}
}


seSpectrumPlot.prototype= {
    x: null, y:null, //the scale objects for x and y direction
    xmin: null, xmax:null, //the minimum and maximum x values
    xAxis: null, yAxis:null, //the svg x and y axes
    width: null, height:null,
    data: null, //the data object
    svg: null, //the svg rendering context
    line: null, //the line of the plot
    zoom: null, //the local zoom behavior
    freshPlot: true, // a flag indicating if this plot is newly built or not

    draw: function(){
        var _this = this;
        this.svg.select(".x.axis").call(this.xAxis);
        this.svg.select(".y.axis").call(this.yAxis);
        var newLine = d3.svg.line()
        .x(function (d) { return _this.x(d[0]); })
        .y(function (d) { return _this.y(d[1]); });
        this.line.attr('d', newLine(_this.data));
    },

    setData: function(data, xRange=undefined){
        this.data = data;

        if (xRange === undefined){
            var xExt = d3.extent(this.data, function(d) { return d[0]; });
        }else{
            var xExt = d3.extent(xRange);
        }
        
        var yExt = d3.extent(this.data, function(d) { return d[1]; });

        if (this.freshPlot == true){
            this.x.domain(xExt).nice();
            this.freshPlot = false;
        }

        this.y.domain(yExt).nice();

        this.xmin = xExt[0];
        this.xmax = xExt[1];

        var _this = this;
        var x = this.x;

        var zoom = d3.behavior.zoom()
        .x(x)
        .on('zoom', function() {
            /* 
            // Restrict zooming to actual data range: (is buggy and therefore disabled currently)
            if (x.domain()[0] < _this.xmin) {
                var xP = zoom.translate()[0] - x(_this.xmin) + x.range()[0];
                zoom.translate([xP, 0]);
            } else if (x.domain()[1] > _this.xmax) {
                var xP = zoom.translate()[0] - x(_this.xmax) + x.range()[1];
                zoom.translate([xP, 0]);
            }*/
            //updateViewportFromChart();
            _this.draw();
        });
        this.svg.call(zoom);
        this.draw();
    }


}
/******************************************************************************************************/
