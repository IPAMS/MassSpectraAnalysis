/******************************************************************************************************/
/** DataModel: 
 *  A simple data model for the metadata of the measurements / simulations shown by by the DIAExplorer, 
 *  bundeled with some helping methods to provide reasonable access to the data 
 */

/**
 * DataModel constructor
 */
var seDataModel =function (){ 

}

seDataModel.prototype= {
    inp:null,       // the parsed json input data / configuration data 
    ap:null,        // "active parameters": array of indices of the parameters which are accessible with faders by the user, 
    parNames:null,  // the parsed names / lables of the parameters with the numerical data of the distinct datapoints
    activeParNames:null, // the parsed active names / labels of the active parameters 
    apIncrements:null, // the increments of the individual active parameters 
    imgLnkIndex:null,  // the index of the image link column (this column contains the filenames / links to the image files)
    idParameter:null,    //the parameter index with the id parameter (the parameter which is used for URL retrieval)
    d: null,        // the actual numerical (column) data
    minima: null,   // vector of minimas 
    maxima: null,   // vector of maximas
    nd: 0,          // number of datapoints	
    imgs: null,     // an array with the images of the datapoints
    distances: null,     // the distances of the datapoints to the actual parameter space point (the "cursor" in the parameter space)
    filtered: null,  // boolean array if the individual datapoints are filtered or not
    plotConfiguration: null, //the configuration object array containing the scatter plot configuration 
    spectrumConfiguration: null, //the configuration object array containing the spectrum plot configuration 
	
	/**
	 * Gets the parameter channel index of an active (user accessible) parameter channel 
	 * 
	 * @param {int} activeParamChIndex: the index of the active parameter (in the space of active channels)
	 * @return {int}: the parameter channel index (among all parameter channels) of the given 
	 *     active parameter channel with the channel index "activeParamChIndex" (among the active parameters)
	 * 
	 * Example: 
	 *     we have parameter channels A,B,C,D; channel A and C are active, then channel C has index 1 among the active channels and 2 among all channels, 
	 *     therefore this method would return 2 if it is called with 1 as parameter  
	 */
	active: function(activeParamChIndex){
	    return this.ap[activeParamChIndex]
	},
	
	/**
	 * Gets a value from the input JSON data
	 * 
	 * @param {int} index: the index of the data point
	 * @param {int} parameterIndex: the index of the parameter (in all parameter columns, to get the active parameters use the "active" method)
	 * @return: the value of the parameter channel of the given datapoint 
	 */
	getValue: function(index, parameterIndex){
		return this.d[index][parameterIndex]; 
	},
	
	/**
	 * Gets the image link for a datapoint
	 *
	 * @param {int} index: the index of the data point
	 * @return {String}: the image link of the given data point
	 */
	getImageLink: function(index){           
	   return this.getValue(index,this.imgLnkIndex); 
	}, 
	
	   
    /**
     * Gets the image of a datapoint
     * 
     * @param {String}: imageBasePath the base path where the image files are located
     * @param {integer}: index the index of the datapoint
     */
    getImage: function(imageBasePath,index){
        //TODO: this code gives flickers in Opera 
        //Possible solution: call a callback function which changes the plot
        //the callback function has to be called with the onload event
        var pic; 
        if (this.imgs[index] == null){ //the image isn't in the cache => load it
            pic = new Image(); //actually the image is kept only in an array, there is no mechanism to keep the images somewhere in the DOM actually
            pic.src = imageBasePath+this.getImageLink(index);
        } else {
            pic = this.imgs[index]; 
        } 
        return pic; 
    },


    /**
     * Gets the two dimensional point data (positions of all 
     *     the datapoints in two data dimensions)  
     * 
     * TODO: comments
     */
    getXYZDimensionData: function(pIndexX,pIndexY,pIndexZ){
        var pointData = new Array(this.nd);
        
        for (var i=0; i<this.nd; i++){
            pointData[i] = {
                index:i,
                x:this.getValue(i,pIndexX),
                y:this.getValue(i,pIndexY),
                z:this.getValue(i,pIndexZ),
                distance:this.distances[i],
                filtered:this.filtered[i]};
        }
        return pointData; 
    },


    /**
     * Imports the data from a given JSON input data stream
     * (into this instance of the data model) 
     * 
     * @param {String} dataURL the URL to read the JSON data from 
     */ 
    importDataFromJSON: function(dataURL){
        // Import the whole JSON input object: 
        var http = new XMLHttpRequest();
        http.open("GET", dataURL, false);
        http.send(null);
        if (http.readyState == 4){
            this.inp = jQuery.parseJSON( http.responseText );
            
            // parse parameter names and active parameters: 
            this.parNames = this.inp.parameter_names;
            this.ap = this.inp.active_parameters; 
            this.idParameter = this.inp.id_parameter;
            
            // fill active parameter names:
            this.aParNames = [] 
            for (k in this.ap) {
                this.aParNames.push(this.parNames[this.ap[k]]);
            }  
        
            this.apIncrements = this.inp.parameter_increments;
            
            // get plot configuration: 
            this.plotConfiguration = this.inp.plot_configuration;

            // get spectrum plot configuration:
            this.spectrumConfiguration = this.inp.spectrum_configuration;
            
            //get column data: 
            this.d = this.inp.data; 
            this.nd = this.d.length; 

            this.imgLnkIndex = this.parNames.indexOf('image_file');

            //create (empty) distance vector for every datapoint: 
            this.distances = new Array(this.nd);
            this.filtered  = new Array(this.nd);            
            for (var i=0; i<this.nd; i++){
                this.distances[i] = [0];
                this.filtered[i]  = [false];
            }

            //fill extrema vectors for the active parameter channels / init image cache array:  
            this.minima = new Array(this.ap.length);
            this.maxima = new Array(this.ap.length);
            this.imgs = new Array(this.ap.length);
 
            for (var i=0; i<this.ap.length; i++){
                this.minima[i] = this.searchMinimum(this.active(i));				
                this.maxima[i] = this.searchMaximum(this.active(i));
                this.imgs[i] = null;   	
            }


        }
	},

    /**
     * Gets the names of a parameter
     * 
     * @param {Integer} index: the index of the parameter
     * @returns {String}: the name of a parameter with the index index
     */
    getParameterName: function(index){
        return this.parNames[index];
    },	
	
	
	/**
	 * Gets the names of the active (user accessible) parameter space dimensions from the imported configuration
	 * 
	 * @returns {Array(Strings)}: a string array, with the names of the active parameter space dimensions
	 */
	getActiveParameterNames: function(){
	    return this.aParNames;
	},
	
	/**
	 * Gets the number of active parameters in the DataModel
	 * 
	 * @returns {integer}: the number of active parameters 
	 * 
	 */
	getNumberOfActiveParameters: function(){
	    return this.ap.length; 
	},

	/**
	 * Searches and returns the maximum value of all data points in a parameter space dimension
	 * (the method does not check if the parameter is really a numeric parameter) 
	 * 
	 * @param {Integer}: paramIndex the index of the parameter to search the maximum for
	 * @returns {Number}: the maximum value in the given parameter dimension
	 */ 
	searchMaximum: function(paramIndex){
		var max = this.d[0][paramIndex]; 
		for (var i=0; i<this.nd;i++){
			if (this.d[i][paramIndex] > max){
				max = this.d[i][paramIndex];
			}
		}
		return max; 
	},
	
	/**
	 * Searches and returns the minimum of the given parameter in a parameter space dimension
	 * (the method does not check if the parameter is really a numeric parameter)
	 * 
	 * @param {Object}: paramIndex the index of the parameter to search the minimum for
	 * @returns {Number}: the minimum value on the given parameter dimension 
	 */
	searchMinimum: function(paramIndex){
		var min = this.d[0][paramIndex]; 
		
		for (var i=0; i<this.nd;i++){
			if (this.d[i][paramIndex] < min){
				min = this.d[i][paramIndex];
			}
		}
		return min; 
	},

	/**
	 * Gets the minimum of the given active parameter (from the extrema value cache)
	 * 
	 * @param {Integer}: paramIndex the index of the parameter to return the minimum for
	 * @returns {Number}: the minimum of the given active parameter channel 
	 */
	getActiveMinimum: function(paramIndex){
		return this.minima[paramIndex]; 
	}, 

	/**
	 * Gets the maximum of the given parameter (from the extrema value cache)
	 * 
	 * @param {Integer}: paramIndex the index of the parameter to return the maximum for
	 * @returns{Number}: the maximum of the giben active parameter channel  
	 */
	getActiveMaximum: function(paramIndex){
		return this.maxima[paramIndex]; 
	},

    /**
     * Returns the datapoint index from a given dataset backend id (usually passed in by an url parameter)
     */
    getIndexFromId: function(id) {
        let id_decoded = decodeURIComponent(id.replace(/\+/g, '%20'));
        //make a simple search: 
        for (var i=0; i<this.nd; i++){
            console.log(id_decoded, this.getValue(i,this.idParameter));
            if (this.getValue(i,this.idParameter) == id_decoded){
                return i;
            }
        }
    },
    
    /**
     * Returns the datapoint backend id from a given dataset index
     */
    getIdFromIndex: function(index) {
        return this.getValue(index,this.idParameter);
    } 
}
/******************************************************************************************************/


